# SeraNet Mobile (Flutter)

Ethiopia-first, low-data job marketplace client for the existing **Django + DRF** backend in this repo.

## Stack

- **Flutter** (Material 3), **Riverpod** (notifier-style providers)
- **Dio** with JWT attach, refresh-on-401, one retry on timeouts / connection errors
- **Hive** for access/refresh tokens, cached job feed JSON, cached profile JSON, UI prefs (salary privacy, dark mode)
- **go_router** for navigation + auth redirects
- **share_plus** for WhatsApp / Telegram / SMS style sharing of job summaries

## Extra product features implemented (from spec)

1. **Dark mode** (manual + system) with Ethiopian-inspired green / gold palette  
2. **Offline-first touches**: last job feed + profile cached in Hive; saved jobs list requires network but feed still browsable from cache after first load  
3. **Social share** on job detail  

## Performance notes

- No Firebase (keeps install smaller; target **&lt; 25MB** release APK when built with `minifyEnabled` / split per ABI).
- Vertical **PageView** feed with lazy page fetch (loads next page near end of list).
- JSON-only API usage; no heavy image carousel (company logos optional later).

## API configuration

1. Copy `assets/env/.env.example` → `assets/env/.env` (`.env` is gitignored).
2. Set `API_BASE` to your Django root **including** `/api` and **no** trailing slash, for example:
   - Android emulator → host: `http://10.0.2.2:8000/api`
   - Physical device on LAN: `http://192.168.x.x:8000/api`

Native apps do **not** hit browser CORS; ensure the device can reach the host IP and port.

## Backend endpoints used

| Area | Method | Path |
|------|--------|------|
| Register | POST | `/api/auth/register/` |
| Login | POST | `/api/auth/login/` |
| Refresh | POST | `/api/auth/token/refresh/` |
| Profile | GET/PATCH | `/api/auth/profile/` |
| Jobs list | GET | `/api/jobs/` |
| Job detail | GET | `/api/jobs/<id>/` |
| Fields | GET | `/api/jobs/fields/` |
| Departments | GET | `/api/jobs/fields/<slug>/departments/` |
| Recommendations | GET | `/api/jobs/recommendations/` (seeker JWT) |
| Create job | POST | `/api/jobs/create/` (company JWT) |
| Apply | POST | `/api/applications/apply/<job_id>/` |
| My applications | GET | `/api/applications/` |
| Saved jobs | GET | `/api/applications/saved/` |
| Toggle save | POST | `/api/applications/save/<job_id>/` |
| Update status | PATCH | `/api/applications/<id>/status/` |
| Applicants | GET | `/api/applications/job/<job_id>/applicants/` |
| Company register | POST | `/api/company/register/` |
| Company profile | GET | `/api/company/profile/` |
| Company jobs | GET | `/api/company/jobs/` |

Featured job price constant is mirrored as `AppConfig.featuredJobPriceEtb` (500) — keep aligned with backend `FEATURED_JOB_PRICE_ETB`.

## Run

```bash
cd seranet_mobile
flutter pub get
flutter run
```

## Build release APK

```bash
flutter build apk --release
```

Output: `build/app/outputs/flutter-apk/app-release.apk`

For smaller downloads use ABI splits:

```bash
flutter build apk --release --split-per-abi
```

## Clean architecture (lib/)

- `core/` — config, theme, Hive boxes, Dio + JWT interceptor  
- `models/` — small hand-written DTOs  
- `repositories/` — API calls only  
- `providers/` — Riverpod notifiers / filter state  
- `features/` — screens grouped by flow  
- `router/` — `GoRouter` + auth redirects  

## Testing

```bash
flutter test
```

Use Android Studio network throttling or `adb` latency to simulate slow 3G; Dio retry covers a single transient failure.

## Not in this MVP (hooks for later)

- Push notifications (FCM) — would add weight; use polling on resume or add FCM when ready  
- Voice search (Amharic / Oromo) — add `speech_to_text` + backend search param when available  
- One-tap PDF CV — add `pdf` package + template when product wants it  
- Riverpod codegen / Freezed — skipped to keep tooling minimal  
