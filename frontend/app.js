/* ORBITAL Mission Control — Interactive Ground Track Frontend */
(() => {
  "use strict";

  const state = {
    group: "STATIONS",
    source: "loading",
    sourceLabel: "",
    satellites: [],
    filtered: [],
    regimeFilter: "ALL",
    searchQuery: "",
    selectedId: null,
    track: null, // payload from /api/track
    layers: {
      grid: true,
      terminator: true,
      band: true,
      trail: true,
    },
    playing: false,
    playPos: 0, // float index in [0, points.length - 1]
    playSpeed: 4,
    lastFrameTs: null,
    hoverPoint: null,
    animPhase: 0,
  };

  // DOM References
  const el = {
    groupSelect: document.getElementById("group-select"),
    refreshBtn: document.getElementById("refresh-btn"),
    eduToggleBtn: document.getElementById("edu-toggle-btn"),
    eduCloseBtn: document.getElementById("edu-close-btn"),
    eduDrawer: document.getElementById("edu-drawer"),
    sourceBadge: document.getElementById("source-badge"),
    utcClock: document.getElementById("utc-clock"),
    noticeBanner: document.getElementById("notice-banner"),
    noticeText: document.getElementById("notice-text"),
    noticeDismiss: document.getElementById("notice-dismiss"),
    satCount: document.getElementById("sat-count"),
    searchInput: document.getElementById("search-input"),
    satList: document.getElementById("satellite-list"),
    mapSatName: document.getElementById("map-sat-name"),
    mapSatMeta: document.getElementById("map-sat-meta"),
    mapStage: document.getElementById("map-stage"),
    canvas: document.getElementById("orbital-canvas"),
    tooltip: document.getElementById("map-tooltip"),
    mapLoading: document.getElementById("map-loading"),
    playBtn: document.getElementById("play-btn"),
    playIcon: document.getElementById("play-icon"),
    playLabel: document.getElementById("play-label"),
    resetBtn: document.getElementById("reset-btn"),
    speedSelect: document.getElementById("speed-select"),
    scrubber: document.getElementById("time-scrubber"),
    scrubTime: document.getElementById("scrub-time"),
    scrubStep: document.getElementById("scrub-step"),
    durationSelect: document.getElementById("duration-select"),
    intervalSelect: document.getElementById("interval-select"),
    exportCsvBtn: document.getElementById("export-csv-btn"),
    regimeBadge: document.getElementById("regime-badge"),
    detailCatnr: document.getElementById("detail-catnr"),
    detailObjid: document.getElementById("detail-objid"),
    detailEpoch: document.getElementById("detail-epoch"),
    detailSource: document.getElementById("detail-source"),
    metricLat: document.getElementById("metric-lat"),
    metricLon: document.getElementById("metric-lon"),
    metricAlt: document.getElementById("metric-alt"),
    metricPeriod: document.getElementById("metric-period"),
    metricInc: document.getElementById("metric-inc"),
    metricEcc: document.getElementById("metric-ecc"),
    metricSpeed: document.getElementById("metric-speed"),
    metricMm: document.getElementById("metric-mm"),
    elRaan: document.getElementById("el-raan"),
    elArgp: document.getElementById("el-argp"),
    elMa: document.getElementById("el-ma"),
    elSma: document.getElementById("el-sma"),
    elBstar: document.getElementById("el-bstar"),
    meterLabel: document.getElementById("meter-label"),
    meterMarker: document.getElementById("meter-marker"),
    eduPeriodLive: document.getElementById("edu-period-live"),
    eduSmaLive: document.getElementById("edu-sma-live"),
    eduSpeedLive: document.getElementById("edu-speed-live"),
    eduIncLive: document.getElementById("edu-inc-live"),
  };

  const ctx = el.canvas.getContext("2d");

  // ---------- Helpers ----------
  function showNotice(message) {
    if (!message) {
      el.noticeBanner.classList.add("hidden");
      return;
    }
    el.noticeText.textContent = message;
    el.noticeBanner.classList.remove("hidden");
  }

  function formatUtcShort(isoString) {
    if (!isoString) return "--";
    const d = new Date(isoString);
    if (Number.isNaN(d.getTime())) return isoString;
    return d.toISOString().replace("T", " ").slice(0, 19) + " UTC";
  }

  function formatLat(deg) {
    if (deg == null) return "--";
    const dir = deg >= 0 ? "N" : "S";
    return `${Math.abs(deg).toFixed(3)}° ${dir}`;
  }

  function formatLon(deg) {
    if (deg == null) return "--";
    const dir = deg >= 0 ? "E" : "W";
    return `${Math.abs(deg).toFixed(3)}° ${dir}`;
  }

  function updateClock() {
    const now = new Date();
    el.utcClock.textContent = now.toISOString().slice(11, 19) + " UTC";
  }

  // Approximate subsolar point (lat/lon) from UTC date for day/night terminator.
  function computeSubsolarPoint(date) {
    const jd = date.getTime() / 86400000 + 2440587.5;
    const n = jd - 2451545.0;
    const meanLon = ((280.460 + 0.9856474 * n) % 360 + 360) % 360;
    const meanAnom = ((357.528 + 0.9856003 * n) % 360 + 360) % 360;
    const rad = Math.PI / 180;
    const eclLon =
      meanLon +
      1.915 * Math.sin(meanAnom * rad) +
      0.02 * Math.sin(2 * meanAnom * rad);
    const obliq = 23.439 - 0.0000004 * n;
    const sinDec = Math.sin(obliq * rad) * Math.sin(eclLon * rad);
    const dec = Math.asin(sinDec) / rad;

    const eqTime =
      meanLon -
      Math.atan2(
        Math.cos(obliq * rad) * Math.sin(eclLon * rad),
        Math.cos(eclLon * rad)
      ) /
        rad;
    const gmst =
      ((280.46061837 + 360.98564736629 * n) % 360 + 360) % 360;
    const ra =
      Math.atan2(
        Math.cos(obliq * rad) * Math.sin(eclLon * rad),
        Math.cos(eclLon * rad)
      ) / rad;
    let subLon = ra - gmst;
    subLon = ((subLon + 540) % 360) - 180;
    void eqTime;
    return { lat: dec, lon: subLon };
  }

  // Interpolate smoothly along ground track points while respecting ±180° wrap.
  function interpolatePoint(points, floatIdx) {
    if (!points || points.length === 0) return null;
    const clamped = Math.max(0, Math.min(points.length - 1, floatIdx));
    const i0 = Math.floor(clamped);
    const i1 = Math.min(points.length - 1, i0 + 1);
    const t = clamped - i0;
    const p0 = points[i0];
    const p1 = points[i1];
    if (i0 === i1 || t === 0) return { ...p0 };

    let dLon = p1.longitude - p0.longitude;
    if (dLon > 180) dLon -= 360;
    if (dLon < -180) dLon += 360;
    let lon = p0.longitude + dLon * t;
    if (lon > 180) lon -= 360;
    if (lon < -180) lon += 360;

    const t0 = new Date(p0.timestamp).getTime();
    const t1 = new Date(p1.timestamp).getTime();
    const iso =
      Number.isFinite(t0) && Number.isFinite(t1)
        ? new Date(t0 + (t1 - t0) * t).toISOString()
        : p0.timestamp;

    return {
      timestamp: iso,
      latitude: p0.latitude + (p1.latitude - p0.latitude) * t,
      longitude: lon,
      altitude_km: p0.altitude_km + (p1.altitude_km - p0.altitude_km) * t,
    };
  }

  // ---------- Projection ----------
  function getMapRect() {
    const w = el.canvas.clientWidth || 800;
    const h = el.canvas.clientHeight || 400;
    return { x: 0, y: 0, w, h };
  }

  function lonLatToXY(lon, lat, rect) {
    const x = rect.x + ((lon + 180) / 360) * rect.w;
    const y = rect.y + ((90 - lat) / 180) * rect.h;
    return [x, y];
  }

  function xyToLonLat(x, y, rect) {
    const lon = ((x - rect.x) / rect.w) * 360 - 180;
    const lat = 90 - ((y - rect.y) / rect.h) * 180;
    return [lon, lat];
  }

  function resizeCanvas() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = el.mapStage.clientWidth || 800;
    const h = el.mapStage.clientHeight || 400;
    if (el.canvas.width !== Math.round(w * dpr) || el.canvas.height !== Math.round(h * dpr)) {
      el.canvas.width = Math.round(w * dpr);
      el.canvas.height = Math.round(h * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  // ---------- Drawing ----------
  function drawBackground(rect) {
    const grad = ctx.createRadialGradient(
      rect.w * 0.5,
      rect.h * 0.5,
      rect.w * 0.05,
      rect.w * 0.5,
      rect.h * 0.5,
      rect.w * 0.65
    );
    grad.addColorStop(0, "#0b1930");
    grad.addColorStop(0.65, "#060e1d");
    grad.addColorStop(1, "#040812");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, rect.w, rect.h);
  }

  function drawGrid(rect) {
    ctx.save();
    ctx.lineWidth = 1;
    ctx.font = '10px "JetBrains Mono", Consolas, monospace';

    // Longitude lines every 30°
    for (let lon = -150; lon <= 150; lon += 30) {
      const [x] = lonLatToXY(lon, 0, rect);
      ctx.strokeStyle = lon === 0 ? "rgba(56, 189, 248, 0.25)" : "rgba(125, 165, 220, 0.09)";
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, rect.h);
      ctx.stroke();

      ctx.fillStyle = "rgba(147, 167, 198, 0.45)";
      ctx.fillText(`${lon}°`, x + 3, 12);
    }

    // Latitude lines every 15°
    for (let lat = -75; lat <= 75; lat += 15) {
      const [, y] = lonLatToXY(0, lat, rect);
      ctx.strokeStyle = lat === 0 ? "rgba(56, 189, 248, 0.28)" : "rgba(125, 165, 220, 0.09)";
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(rect.w, y);
      ctx.stroke();

      if (lat % 30 === 0) {
        ctx.fillStyle = "rgba(147, 167, 198, 0.45)";
        ctx.fillText(`${lat}°`, 5, y - 3);
      }
    }
    ctx.restore();
  }

  function drawWorld(rect) {
    const polys = window.WORLD_POLYGONS || [];
    ctx.save();
    ctx.fillStyle = "#11223d";
    ctx.strokeStyle = "rgba(96, 165, 250, 0.34)";
    ctx.lineWidth = 1;

    for (const ring of polys) {
      if (!ring.length) continue;
      ctx.beginPath();
      ring.forEach(([lon, lat], idx) => {
        const [x, y] = lonLatToXY(lon, lat, rect);
        if (idx === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      });
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    }
    ctx.restore();
  }

  function drawTerminator(rect, date) {
    const sun = computeSubsolarPoint(date);
    const rad = Math.PI / 180;
    const dec = sun.lat * rad;
    const tanDec = Math.tan(dec);

    ctx.save();
    ctx.beginPath();
    const steps = 180;
    const nightIsSouth = sun.lat >= 0;

    for (let i = 0; i <= steps; i++) {
      const lon = -180 + (360 * i) / steps;
      const ha = (lon - sun.lon) * rad;
      let termLat;
      if (Math.abs(tanDec) < 1e-4) {
        termLat = 0;
      } else {
        termLat = Math.atan(-Math.cos(ha) / tanDec) / rad;
      }
      const [x, y] = lonLatToXY(lon, termLat, rect);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }

    if (nightIsSouth) {
      ctx.lineTo(rect.w, rect.h);
      ctx.lineTo(0, rect.h);
    } else {
      ctx.lineTo(rect.w, 0);
      ctx.lineTo(0, 0);
    }
    ctx.closePath();
    ctx.fillStyle = "rgba(2, 6, 18, 0.42)";
    ctx.fill();

    // Subtle twilight edge
    ctx.strokeStyle = "rgba(251, 191, 36, 0.25)";
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    for (let i = 0; i <= steps; i++) {
      const lon = -180 + (360 * i) / steps;
      const ha = (lon - sun.lon) * rad;
      const termLat =
        Math.abs(tanDec) < 1e-4 ? 0 : Math.atan(-Math.cos(ha) / tanDec) / rad;
      const [x, y] = lonLatToXY(lon, termLat, rect);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // Subsolar marker
    const [sx, sy] = lonLatToXY(sun.lon, sun.lat, rect);
    const glow = ctx.createRadialGradient(sx, sy, 2, sx, sy, 18);
    glow.addColorStop(0, "rgba(251, 191, 36, 0.65)");
    glow.addColorStop(1, "rgba(251, 191, 36, 0)");
    ctx.fillStyle = glow;
    ctx.beginPath();
    ctx.arc(sx, sy, 18, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#fde68a";
    ctx.beginPath();
    ctx.arc(sx, sy, 3.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawInclinationBand(rect, inclinationDeg) {
    if (!Number.isFinite(inclinationDeg)) return;
    const effInc = inclinationDeg <= 90 ? inclinationDeg : 180 - inclinationDeg;
    const [, yTop] = lonLatToXY(0, effInc, rect);
    const [, yBot] = lonLatToXY(0, -effInc, rect);

    ctx.save();
    ctx.fillStyle = "rgba(56, 189, 248, 0.045)";
    ctx.fillRect(0, yTop, rect.w, yBot - yTop);
    ctx.strokeStyle = "rgba(56, 189, 248, 0.25)";
    ctx.setLineDash([4, 6]);
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(0, yTop);
    ctx.lineTo(rect.w, yTop);
    ctx.moveTo(0, yBot);
    ctx.lineTo(rect.w, yBot);
    ctx.stroke();
    ctx.restore();
  }

  function strokeSegmentedTrack(points, rect, style) {
    if (!points || points.length < 2) return;
    ctx.save();
    ctx.strokeStyle = style.color;
    ctx.lineWidth = style.width;
    ctx.lineJoin = "round";
    ctx.lineCap = "round";
    if (style.dash) ctx.setLineDash(style.dash);
    if (style.shadowColor) {
      ctx.shadowColor = style.shadowColor;
      ctx.shadowBlur = style.shadowBlur || 8;
    }

    ctx.beginPath();
    for (let i = 0; i < points.length; i++) {
      const p = points[i];
      const [x, y] = lonLatToXY(p.longitude, p.latitude, rect);
      if (i === 0) {
        ctx.moveTo(x, y);
      } else {
        const prev = points[i - 1];
        if (Math.abs(p.longitude - prev.longitude) > 180) {
          ctx.stroke();
          ctx.beginPath();
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }
      }
    }
    ctx.stroke();
    ctx.restore();
  }

  function drawSatelliteDot(x, y, color, radius, glow) {
    ctx.save();
    if (glow) {
      ctx.shadowColor = color;
      ctx.shadowBlur = 12;
    }
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawOtherSatellites(rect) {
    for (const sat of state.filtered) {
      if (!sat.position || sat.catalogue_id === state.selectedId) continue;
      const [x, y] = lonLatToXY(sat.position.longitude, sat.position.latitude, rect);
      ctx.save();
      ctx.fillStyle = "rgba(148, 163, 184, 0.5)";
      ctx.beginPath();
      ctx.arc(x, y, 2.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }

  function renderFrame() {
    resizeCanvas();
    const rect = getMapRect();
    drawBackground(rect);
    if (state.layers.grid) drawGrid(rect);
    drawWorld(rect);

    const track = state.track;
    const current = track ? interpolatePoint(track.points, state.playPos) : null;
    const refDate = current ? new Date(current.timestamp) : new Date();

    if (state.layers.terminator && !Number.isNaN(refDate.getTime())) {
      drawTerminator(rect, refDate);
    }

    if (state.layers.band && track?.satellite) {
      drawInclinationBand(rect, track.satellite.inclination);
    }

    drawOtherSatellites(rect);

    if (track && track.points.length > 0) {
      // Past trail
      if (state.layers.trail && track.trail?.length) {
        const pastChain = [...track.trail, track.points[0]];
        strokeSegmentedTrack(pastChain, rect, {
          color: "rgba(251, 191, 36, 0.55)",
          width: 1.8,
          dash: [5, 5],
        });
      }

      // Ground track points up to current playPos (brighter) and ahead (glowing cyan)
      strokeSegmentedTrack(track.points, rect, {
        color: "#38bdf8",
        width: 2.2,
        shadowColor: "rgba(56, 189, 248, 0.65)",
        shadowBlur: 9,
      });

      // Small dots at sampled points
      ctx.save();
      ctx.fillStyle = "rgba(186, 230, 253, 0.72)";
      for (const p of track.points) {
        const [px, py] = lonLatToXY(p.longitude, p.latitude, rect);
        ctx.beginPath();
        ctx.arc(px, py, 1.9, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();

      // Start and End markers
      const pStart = track.points[0];
      const pEnd = track.points[track.points.length - 1];
      const [sx, sy] = lonLatToXY(pStart.longitude, pStart.latitude, rect);
      const [ex, ey] = lonLatToXY(pEnd.longitude, pEnd.latitude, rect);
      drawSatelliteDot(sx, sy, "#34d399", 4.5, true);
      drawSatelliteDot(ex, ey, "#fb7185", 4.5, true);

      // Active spacecraft marker + pulsing nadir ring
      if (current) {
        const [cx, cy] = lonLatToXY(current.longitude, current.latitude, rect);
        const pulse = 1 + 0.35 * Math.sin(state.animPhase * 3.2);
        const footR = track.satellite.orbit_regime === "GEO" ? 30 :
                      track.satellite.orbit_regime === "MEO" ? 22 : 14;

        ctx.save();
        ctx.strokeStyle = "rgba(56, 189, 248, 0.35)";
        ctx.fillStyle = "rgba(56, 189, 248, 0.08)";
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.arc(cx, cy, footR * pulse, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        // Crosshair ring
        ctx.strokeStyle = "#e0f2fe";
        ctx.lineWidth = 1.8;
        ctx.beginPath();
        ctx.arc(cx, cy, 7.5, 0, Math.PI * 2);
        ctx.stroke();

        drawSatelliteDot(cx, cy, "#38bdf8", 4.2, true);

        // Callout tag
        const label = track.satellite.name;
        ctx.font = '600 11px "Inter", "Segoe UI", sans-serif';
        const tw = ctx.measureText(label).width;
        const lx = cx + tw + 22 > rect.w ? cx - tw - 16 : cx + 12;
        const ly = cy - 18 < 10 ? cy + 20 : cy - 10;
        ctx.fillStyle = "rgba(6, 11, 22, 0.86)";
        ctx.strokeStyle = "rgba(56, 189, 248, 0.5)";
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.roundRect(lx - 5, ly - 11, tw + 10, 17, 5);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = "#f8fafc";
        ctx.fillText(label, lx, ly + 1);
        ctx.restore();
      }
    }

    // Hover highlight
    if (state.hoverPoint) {
      const [hx, hy] = lonLatToXY(state.hoverPoint.longitude, state.hoverPoint.latitude, rect);
      ctx.save();
      ctx.strokeStyle = "#fbbf24";
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.arc(hx, hy, 5.5, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }
  }

  function animateLoop(ts) {
    if (state.lastFrameTs == null) state.lastFrameTs = ts;
    const dt = Math.min(0.1, (ts - state.lastFrameTs) / 1000);
    state.lastFrameTs = ts;
    state.animPhase += dt;

    if (state.playing && state.track && state.track.points.length > 1) {
      state.playPos += dt * state.playSpeed * 0.6;
      const maxIdx = state.track.points.length - 1;
      if (state.playPos >= maxIdx) {
        state.playPos = 0; // loop smoothly
      }
      el.scrubber.value = String(Math.round(state.playPos));
      updatePlaybackTelemetry();
    }

    renderFrame();
    requestAnimationFrame(animateLoop);
  }

  // ---------- UI Updates ----------
  function applyFilters() {
    const q = state.searchQuery.trim().toLowerCase();
    state.filtered = state.satellites.filter((sat) => {
      const regimeOk = state.regimeFilter === "ALL" || sat.orbit_regime === state.regimeFilter;
      if (!regimeOk) return false;
      if (!q) return true;
      return (
        sat.name.toLowerCase().includes(q) ||
        String(sat.catalogue_id).includes(q)
      );
    });
    renderSatelliteList();
  }

  function renderSatelliteList() {
    el.satCount.textContent = String(state.filtered.length);
    if (state.filtered.length === 0) {
      el.satList.innerHTML = `<li class="list-placeholder">No matching satellites.</li>`;
      return;
    }

    el.satList.innerHTML = state.filtered
      .map((sat) => {
        const selected = sat.catalogue_id === state.selectedId ? " selected" : "";
        const alt = sat.position ? `${sat.position.altitude_km.toFixed(0)} km` : `~${sat.approx_altitude_km.toFixed(0)} km`;
        return `
          <li class="satellite-item${selected}" role="option" aria-selected="${sat.catalogue_id === state.selectedId}" data-id="${sat.catalogue_id}">
            <div class="sat-item-top">
              <span class="sat-name" title="${sat.name}">${sat.name}</span>
              <span class="regime-pill regime-${sat.orbit_regime}">${sat.orbit_regime}</span>
            </div>
            <div class="sat-item-bottom">
              <span>#${sat.catalogue_id}</span>
              <span>${alt} · ${sat.period_minutes.toFixed(1)}m</span>
            </div>
          </li>
        `;
      })
      .join("");

    el.satList.querySelectorAll(".satellite-item").forEach((node) => {
      node.addEventListener("click", () => {
        const id = Number(node.dataset.id);
        selectSatellite(id);
      });
    });
  }

  function updateSourceBadge() {
    el.sourceBadge.classList.remove("badge-live", "badge-sample", "badge-muted");
    if (state.source === "live") {
      el.sourceBadge.textContent = "LIVE CELESTRAK";
      el.sourceBadge.classList.add("badge-live");
    } else if (state.source === "sample") {
      el.sourceBadge.textContent = "OFFLINE SAMPLE";
      el.sourceBadge.classList.add("badge-sample");
    } else {
      el.sourceBadge.textContent = "LOADING";
      el.sourceBadge.classList.add("badge-muted");
    }
  }

  function updatePlaybackTelemetry() {
    const track = state.track;
    if (!track || !track.points.length) return;
    const current = interpolatePoint(track.points, state.playPos);
    const stepIdx = Math.round(state.playPos);
    const maxIdx = track.points.length - 1;

    el.scrubTime.textContent = formatUtcShort(current.timestamp);
    el.scrubStep.textContent = `Step ${stepIdx} / ${maxIdx}`;
    el.metricLat.textContent = formatLat(current.latitude);
    el.metricLon.textContent = formatLon(current.longitude);
    el.metricAlt.textContent = `${current.altitude_km.toFixed(1)} km`;
  }

  function updateTelemetryPanel(sat) {
    if (!sat) return;
    el.mapSatName.textContent = sat.name;
    el.mapSatMeta.textContent =
      `NORAD #${sat.catalogue_id} · ${sat.orbit_regime} · ${state.track?.duration_hours ?? 3}h forecast (${state.track?.interval_minutes ?? 5}m steps)`;

    el.regimeBadge.textContent = sat.orbit_regime;
    el.regimeBadge.className = `regime-pill regime-${sat.orbit_regime}`;
    el.detailCatnr.textContent = String(sat.catalogue_id);
    el.detailObjid.textContent = sat.object_id || "--";
    el.detailEpoch.textContent = formatUtcShort(sat.epoch);
    el.detailSource.textContent = state.source === "live" ? "CelesTrak OMM" : "Sample Fixture";

    el.metricPeriod.textContent = `${sat.period_minutes.toFixed(2)} min`;
    el.metricInc.textContent = `${sat.inclination.toFixed(3)}°`;
    el.metricEcc.textContent = sat.eccentricity.toFixed(6);
    el.metricSpeed.textContent = `${sat.circular_speed_km_s.toFixed(2)} km/s`;
    el.metricMm.textContent = `${sat.mean_motion.toFixed(4)} /d`;

    el.elRaan.textContent = `${sat.raan.toFixed(3)}°`;
    el.elArgp.textContent = `${sat.argument_of_pericenter.toFixed(3)}°`;
    el.elMa.textContent = `${sat.mean_anomaly.toFixed(3)}°`;
    el.elSma.textContent = `${sat.semi_major_axis_km.toLocaleString(undefined, { maximumFractionDigits: 1 })} km`;
    el.elBstar.textContent = sat.bstar.toExponential(3);

    // Log-ish visual scale for altitude meter (LEO < 2000, MEO 2000-35286, GEO ~35786)
    const alt = Math.max(150, sat.approx_altitude_km);
    let pct;
    if (alt <= 2000) {
      pct = (alt / 2000) * 32;
    } else if (alt <= 35286) {
      pct = 32 + ((alt - 2000) / (35286 - 2000)) * 52;
    } else {
      pct = Math.min(98, 84 + ((alt - 35286) / 10000) * 14);
    }
    el.meterMarker.style.left = `${pct.toFixed(1)}%`;
    el.meterLabel.textContent = `~${sat.approx_altitude_km.toFixed(0)} km`;

    // Educational live math values
    el.eduPeriodLive.textContent = `1440 / ${sat.mean_motion.toFixed(4)} = ${sat.period_minutes.toFixed(2)} min`;
    el.eduSmaLive.textContent = `a ≈ ${sat.semi_major_axis_km.toFixed(1)} km (alt ≈ ${sat.approx_altitude_km.toFixed(1)} km)`;
    el.eduSpeedLive.textContent = `v ≈ ${sat.circular_speed_km_s.toFixed(3)} km/s`;
    const effInc = sat.inclination <= 90 ? sat.inclination : 180 - sat.inclination;
    el.eduIncLive.textContent = `Bounds: −${effInc.toFixed(1)}° to +${effInc.toFixed(1)}° lat`;
  }

  // ---------- API Calls ----------
  async function loadGroup(group, forceRefresh = false) {
    state.group = group;
    state.playing = false;
    syncPlayButton();
    el.satList.innerHTML = `<li class="list-placeholder">Loading ${group}…</li>`;
    el.mapLoading.classList.remove("hidden");

    try {
      const url = `/api/satellites?group=${encodeURIComponent(group)}${forceRefresh ? "&refresh=1" : ""}`;
      const res = await fetch(url);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();

      state.source = data.source;
      state.sourceLabel = data.source_label;
      state.satellites = data.satellites || [];
      updateSourceBadge();
      showNotice(data.warning || "");
      applyFilters();

      if (state.satellites.length > 0) {
        const hasIss = state.satellites.find((s) => s.catalogue_id === 25544);
        const keepCurrent = state.satellites.find((s) => s.catalogue_id === state.selectedId);
        const target = keepCurrent || hasIss || state.satellites[0];
        await selectSatellite(target.catalogue_id);
      } else {
        state.track = null;
      }
    } catch (err) {
      showNotice(`Failed to load satellite data: ${err.message}`);
    } finally {
      el.mapLoading.classList.add("hidden");
    }
  }

  async function selectSatellite(catalogueId) {
    state.selectedId = catalogueId;
    renderSatelliteList();
    await loadTrack();
  }

  async function loadTrack() {
    if (state.selectedId == null) return;
    const duration = Number(el.durationSelect.value) || 3;
    const interval = Number(el.intervalSelect.value) || 5;
    el.mapLoading.classList.remove("hidden");

    try {
      const url =
        `/api/track?group=${encodeURIComponent(state.group)}` +
        `&catnr=${encodeURIComponent(state.selectedId)}` +
        `&duration=${duration}&interval=${interval}`;
      const res = await fetch(url);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();

      state.track = data;
      state.playPos = 0;
      el.scrubber.min = "0";
      el.scrubber.max = String(Math.max(0, data.points.length - 1));
      el.scrubber.value = "0";

      updateTelemetryPanel(data.satellite);
      updatePlaybackTelemetry();
    } catch (err) {
      showNotice(`Could not propagate satellite #${state.selectedId}: ${err.message}`);
    } finally {
      el.mapLoading.classList.add("hidden");
    }
  }

  function syncPlayButton() {
    el.playIcon.textContent = state.playing ? "❚❚" : "▶";
    el.playLabel.textContent = state.playing ? "Pause" : "Play";
  }

  function exportCsv() {
    const track = state.track;
    if (!track || !track.points.length) return;
    const lines = ["timestamp_utc,latitude,longitude,altitude_km"];
    for (const p of track.points) {
      lines.push(`${p.timestamp},${p.latitude},${p.longitude},${p.altitude_km}`);
    }
    const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `orbital_${track.satellite.catalogue_id}_track.csv`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  // ---------- Event Wiring ----------
  el.groupSelect.addEventListener("change", () => loadGroup(el.groupSelect.value));
  el.refreshBtn.addEventListener("click", () => loadGroup(state.group, true));
  el.noticeDismiss.addEventListener("click", () => showNotice(""));

  el.searchInput.addEventListener("input", () => {
    state.searchQuery = el.searchInput.value;
    applyFilters();
  });

  document.querySelectorAll(".filter-chips .chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".filter-chips .chip").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.regimeFilter = btn.dataset.regime;
      applyFilters();
    });
  });

  document.querySelectorAll(".layer-toggles .toggle-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      const layer = btn.dataset.layer;
      state.layers[layer] = !state.layers[layer];
      btn.classList.toggle("active", state.layers[layer]);
    });
  });

  el.playBtn.addEventListener("click", () => {
    state.playing = !state.playing;
    syncPlayButton();
  });

  el.resetBtn.addEventListener("click", () => {
    state.playing = false;
    state.playPos = 0;
    el.scrubber.value = "0";
    syncPlayButton();
    updatePlaybackTelemetry();
  });

  el.speedSelect.addEventListener("change", () => {
    state.playSpeed = Number(el.speedSelect.value) || 4;
  });

  el.scrubber.addEventListener("input", () => {
    state.playing = false;
    state.playPos = Number(el.scrubber.value) || 0;
    syncPlayButton();
    updatePlaybackTelemetry();
  });

  el.durationSelect.addEventListener("change", loadTrack);
  el.intervalSelect.addEventListener("change", loadTrack);
  el.exportCsvBtn.addEventListener("click", exportCsv);

  // Educational drawer toggle
  el.eduToggleBtn.addEventListener("click", () => {
    const isHidden = el.eduDrawer.classList.toggle("hidden");
    el.eduToggleBtn.setAttribute("aria-expanded", String(!isHidden));
    setTimeout(resizeCanvas, 20);
  });
  el.eduCloseBtn.addEventListener("click", () => {
    el.eduDrawer.classList.add("hidden");
    el.eduToggleBtn.setAttribute("aria-expanded", "false");
    setTimeout(resizeCanvas, 20);
  });

  // Canvas hover tooltips
  el.canvas.addEventListener("mousemove", (evt) => {
    const bounds = el.canvas.getBoundingClientRect();
    const mx = evt.clientX - bounds.left;
    const my = evt.clientY - bounds.top;
    const rect = getMapRect();

    let nearest = null;
    let bestDist = 18;
    if (state.track?.points) {
      for (const p of state.track.points) {
        const [px, py] = lonLatToXY(p.longitude, p.latitude, rect);
        const d = Math.hypot(mx - px, my - py);
        if (d < bestDist) {
          bestDist = d;
          nearest = p;
        }
      }
    }

    state.hoverPoint = nearest;
    if (nearest) {
      el.tooltip.classList.remove("hidden");
      el.tooltip.innerHTML =
        `${formatUtcShort(nearest.timestamp)}<br>` +
        `Lat ${formatLat(nearest.latitude)} · Lon ${formatLon(nearest.longitude)}<br>` +
        `Alt ${nearest.altitude_km.toFixed(1)} km`;
      const tx = Math.min(bounds.width - 210, mx + 14);
      const ty = Math.max(8, my - 54);
      el.tooltip.style.left = `${tx}px`;
      el.tooltip.style.top = `${ty}px`;
    } else {
      el.tooltip.classList.add("hidden");
    }
  });

  el.canvas.addEventListener("mouseleave", () => {
    state.hoverPoint = null;
    el.tooltip.classList.add("hidden");
  });

  // Allow clicking on a point on the track to jump scrubber there
  el.canvas.addEventListener("click", (evt) => {
    if (!state.track?.points?.length) return;
    const bounds = el.canvas.getBoundingClientRect();
    const mx = evt.clientX - bounds.left;
    const my = evt.clientY - bounds.top;
    const rect = getMapRect();
    let bestIdx = -1;
    let bestDist = 18;
    state.track.points.forEach((p, idx) => {
      const [px, py] = lonLatToXY(p.longitude, p.latitude, rect);
      const d = Math.hypot(mx - px, my - py);
      if (d < bestDist) {
        bestDist = d;
        bestIdx = idx;
      }
    });
    if (bestIdx >= 0) {
      state.playPos = bestIdx;
      el.scrubber.value = String(bestIdx);
      updatePlaybackTelemetry();
    }
  });

  window.addEventListener("resize", resizeCanvas);

  // Boot
  updateClock();
  setInterval(updateClock, 1000);
  loadGroup("STATIONS");
  requestAnimationFrame(animateLoop);
})();
