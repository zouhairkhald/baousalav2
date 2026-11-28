# How to pin a missing building with your phone

Phones only share their location with websites opened in **https**. So we run the app in https on the laptop,
and open it on the phone over the same Wi-Fi.

## Once, on the laptop
```
py tools/make_https_cert.py
```
It prints the address to open on the phone, for example `https://10.121.27.147:8501`.

## Each time
1. On the laptop, start the app in https:
   ```
   py -m streamlit run app.py --server.sslCertFile .streamlit/certs/cert.pem --server.sslKeyFile .streamlit/certs/key.pem
   ```
2. On the phone (same Wi-Fi), open the address printed above.
   The browser warns "not secure / not private" because the certificate is our own: tap **Advanced → Continue**.
3. Go to **Campus map → For the team: pin a building on the map**.
4. Stand right next to the building, choose it, turn on **Use my location**, allow location,
   wait until the accuracy is under about 30 m, then tap **Save**.

## If it doesn't work
- Some Wi-Fi networks (often eduroam) don't let devices talk to each other. Use a phone hotspot for the laptop and phone.
- Plan B: in Google Maps on the phone, press and hold on the building, copy the numbers, and paste them in
  **Or paste coordinates** in the same tool.
