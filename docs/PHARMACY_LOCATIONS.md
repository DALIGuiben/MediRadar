# Pharmacy locations and nearby search

The pharmacy registration form starts with a Google Places address picker. The selected Tunisian place supplies the formatted address, locality, latitude, and longitude. Coordinates from self-registration are stored as declared and are excluded from distance ranking until an operator verifies them.

Set `NEXT_PUBLIC_MAPS_API_KEY` in the ignored root `.env.local` file, then restart the Next.js dev server. The key is used in the browser for the Maps JavaScript API Places autocomplete widget. In Google Cloud, restrict it to the app's HTTP referrers and enable only Maps JavaScript API and Places API (New).

Patient pharmacy search asks for GPS only after the user clicks the location button; choosing a region is the fallback. Distance is a straight-line estimate. Demo pharmacy coordinates and stock are fictional; users should call the pharmacy before travelling. Seeded demo stock timestamps refresh when `backend/seed_platform.py` is run.
