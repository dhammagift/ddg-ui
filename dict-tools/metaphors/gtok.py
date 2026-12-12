# Google access token for the Sheets API from the gsc.json service account (editor on «Mapping Pali-Rus»).
import json, time, base64, urllib.request, urllib.parse
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
k = json.load(open('/root/.secrets/gsc.json'))
key = serialization.load_pem_private_key(k['private_key'].encode(), None)
b = lambda x: base64.urlsafe_b64encode(x).rstrip(b'=')
h = b(json.dumps({"alg": "RS256", "typ": "JWT"}).encode()); now = int(time.time())
c = b(json.dumps({"iss": k['client_email'], "scope": "https://www.googleapis.com/auth/spreadsheets", "aud": "https://oauth2.googleapis.com/token", "iat": now, "exp": now + 3000}).encode())
s = b(key.sign(h + b'.' + c, padding.PKCS1v15(), hashes.SHA256()))
print(json.load(urllib.request.urlopen('https://oauth2.googleapis.com/token', urllib.parse.urlencode({'grant_type': 'urn:ietf:params:oauth:grant-type:jwt-bearer', 'assertion': (h + b'.' + c + b'.' + s).decode()}).encode()))['access_token'])
