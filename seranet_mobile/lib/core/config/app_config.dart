import 'package:flutter_dotenv/flutter_dotenv.dart';

/// Runtime API configuration (from `assets/env/.env`).
abstract final class AppConfig {
  static String get apiBase {
    final v = dotenv.env['API_BASE']?.trim();
    if (v == null || v.isEmpty) return 'http://10.0.2.2:8000/api';
    return v.endsWith('/') ? v.substring(0, v.length - 1) : v;
  }

  /// Featured listing price (ETB) — keep in sync with backend `FEATURED_JOB_PRICE_ETB`.
  static const int featuredJobPriceEtb = 500;
}
