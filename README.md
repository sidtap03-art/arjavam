# Ārjavam

A year-by-year reading (work, relationships, money) in English and Hindi. Based on traditional systems; not a proven predictor.

## Deploy on Vercel
1. Put this folder in a GitHub repository (never commit a `.env` file).
2. In Vercel: Add New > Project > import the repository. Keep the default settings.
3. Create a free Postgres database (Neon or Supabase, from Vercel's Storage/Marketplace tab).
4. In Project > Settings > Environment Variables add:
   - `APP_PASSCODE`  your passcode, 6+ characters (longer is safer)
   - `GEMINI_API_KEY`  your key
   - `DATABASE_URL`  the database connection string (may be added for you)
5. Redeploy. Later pushes to the repository deploy automatically.

Changing `APP_PASSCODE` (then redeploying) signs everyone out.

## Run locally
    pip install -r requirements.txt     # on Windows/Mac or Python other than 3.12, replace the ./wheels line with: pyswisseph
    cp .env.example .env                # fill in APP_PASSCODE
    python dev.py                       # http://127.0.0.1:8000
    python tests/test_app.py

## Privacy
Names, birth details and chats are stored in your database. Messages that need Gemini are sent to Google with the
person's name and saved details; on the free tier Google may use and review them. Tell your testers this.

## Licence
AGPL-3.0 (required by the free Swiss Ephemeris licence). Keep the repository public.
The wheel in `wheels/` is pyswisseph 2.10.3.2 built unchanged from its PyPI source.

## Places
Place names come from GeoNames (CC BY 4.0, geonames.org), packed into lib/places.tsv.gz.

## Access codes
`APP_PASSCODE` is your own (admin) code. Do not share it. Sign in with it and open "Access codes" to create one code per user.
Each code has its own people and chats, on any device. Turning a code off locks that user out; deleting it erases what was saved under it.
Saved per code: names and birth details, chat messages, details picked up from chats, reported past outcomes and the outlooks given.
The screen shows you usage counts only, but whoever controls the database can read what is in it, so tell your users what is stored.
