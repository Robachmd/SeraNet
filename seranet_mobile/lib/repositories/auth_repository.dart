import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/api/dio_client.dart';
import '../core/storage/hive_boxes.dart';
import '../models/user_session.dart';

final authRepositoryProvider = Provider<AuthRepository>((ref) {
  return AuthRepository(ref.watch(dioProvider));
});

class AuthRepository {
  AuthRepository(this._dio);

  final Dio _dio;

  Future<UserSession> login({required String email, required String password}) async {
    final res = await _dio.post<Map<String, dynamic>>(
      'auth/login/',
      data: {'email': email, 'password': password},
    );
    return _fromAuthResponse(res.data!);
  }

  Future<UserSession> register({
    required String email,
    required String password,
    required String passwordConfirm,
    required String role,
  }) async {
    final res = await _dio.post<Map<String, dynamic>>(
      'auth/register/',
      data: {
        'email': email,
        'password': password,
        'password_confirm': passwordConfirm,
        'role': role,
      },
    );
    return _fromAuthResponse(res.data!);
  }

  UserSession _fromAuthResponse(Map<String, dynamic> data) {
    final user = data['user'] as Map<String, dynamic>;
    final tokens = data['tokens'] as Map<String, dynamic>;
    final access = tokens['access'] as String;
    final refresh = tokens['refresh'] as String;
    final email = user['email'] as String;
    final role = user['role'] as String;
    return UserSession(email: email, role: role, access: access, refresh: refresh);
  }

  Future<void> persist(UserSession s) async {
    await HiveBoxes.saveTokens(access: s.access, refresh: s.refresh);
    await HiveBoxes.saveUserMeta(email: s.email, role: s.role);
  }

  Future<UserSession?> restore() async {
    final access = HiveBoxes.access;
    final refresh = HiveBoxes.refresh;
    final email = HiveBoxes.email;
    final role = HiveBoxes.role;
    if (access == null || refresh == null || email == null || role == null) return null;
    return UserSession(email: email, role: role, access: access, refresh: refresh);
  }

  Future<void> logout() => HiveBoxes.clearAuth();
}
