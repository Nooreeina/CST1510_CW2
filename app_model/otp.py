import pyotp


#generate a unique secret key for each user
def generate_otp_secret():
    return pyotp.random_base32()


#generate a uri for the authenticator qrcode
def generate_otp_uri(username, secret):
    totp = pyotp.TOTP(secret)

    return totp.provisioning_uri(
        name=username,
        issuer_name="CST1510 App"
    )


#verify the six digit OTP entered by the user
def verify_otp(secret, code):

    if not isinstance(code, str):
        return False

    if len(code) != 6 or not code.isdigit():
        return False

    totp = pyotp.TOTP(secret)

    return totp.verify(code, valid_window=0)