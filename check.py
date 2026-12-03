import requests
r = requests.get("https://api.github.com/users/akhuzinruslan-alt/repos")
print(r.status_code, r.json() if r.status_code == 200 else r.text)
