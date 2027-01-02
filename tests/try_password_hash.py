from api.auth import hash_password, verify_password


password = "orbitalsecure123"

hashed_password = hash_password(password)

print("Original password:")
print(password)

print("\nHashed password:")
print(hashed_password)

print("\nCorrect password:")
print(verify_password(password, hashed_password))

print("\nIncorrect password:")
print(verify_password("wrongpassword", hashed_password))