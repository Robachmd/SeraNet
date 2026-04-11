import 'dart:convert';

import 'package:hive_flutter/hive_flutter.dart';

/// Lightweight offline cache + auth token storage (Hive, no codegen).
abstract final class HiveBoxes {
  static const auth = 'sn_auth';
  static const cache = 'sn_cache';
  static const prefs = 'sn_prefs';

  static Future<void> init() async {
    await Hive.initFlutter();
    await Future.wait([
      Hive.openBox<String>(auth),
      Hive.openBox<String>(cache),
      Hive.openBox<String>(prefs),
    ]);
  }

  static Box<String> get authBox => Hive.box<String>(auth);
  static Box<String> get cacheBox => Hive.box<String>(cache);
  static Box<String> get prefsBox => Hive.box<String>(prefs);

  static const kAccess = 'access';
  static const kRefresh = 'refresh';
  static const kRole = 'role';
  static const kEmail = 'email';
  static const kHideSalary = 'hide_salary';
  static const kDarkMode = 'dark_mode';

  static String? get access => authBox.get(kAccess);
  static String? get refresh => authBox.get(kRefresh);
  static String? get role => authBox.get(kRole);
  static String? get email => authBox.get(kEmail);

  static Future<void> saveTokens({required String access, required String refresh}) async {
    await authBox.put(kAccess, access);
    await authBox.put(kRefresh, refresh);
  }

  static Future<void> saveUserMeta({required String email, required String role}) async {
    await authBox.put(kEmail, email);
    await authBox.put(kRole, role);
  }

  static Future<void> clearAuth() async {
    await authBox.delete(kAccess);
    await authBox.delete(kRefresh);
    await authBox.delete(kRole);
    await authBox.delete(kEmail);
  }

  static Future<void> cacheJobsFeed(String key, List<Map<String, dynamic>> jobs) async {
    await cacheBox.put('jobs_$key', jsonEncode(jobs));
  }

  static List<Map<String, dynamic>>? readJobsFeed(String key) {
    final raw = cacheBox.get('jobs_$key');
    if (raw == null) return null;
    try {
      final list = jsonDecode(raw) as List<dynamic>;
      return list.cast<Map<String, dynamic>>();
    } catch (_) {
      return null;
    }
  }

  static Future<void> cacheProfile(Map<String, dynamic> profile) async {
    await cacheBox.put('profile', jsonEncode(profile));
  }

  static Map<String, dynamic>? readProfile() {
    final raw = cacheBox.get('profile');
    if (raw == null) return null;
    try {
      return jsonDecode(raw) as Map<String, dynamic>;
    } catch (_) {
      return null;
    }
  }

  static bool get hideSalary => prefsBox.get(kHideSalary) == '1';
  static Future<void> setHideSalary(bool v) => prefsBox.put(kHideSalary, v ? '1' : '0');

  static bool? get darkModeOverride {
    final v = prefsBox.get(kDarkMode);
    if (v == null) return null;
    return v == '1';
  }

  static Future<void> setDarkModeOverride(bool? dark) async {
    if (dark == null) {
      await prefsBox.delete(kDarkMode);
    } else {
      await prefsBox.put(kDarkMode, dark ? '1' : '0');
    }
  }
}
