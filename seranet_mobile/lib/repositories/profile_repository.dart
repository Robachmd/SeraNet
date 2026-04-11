import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/api/dio_client.dart';
import '../core/storage/hive_boxes.dart';

final profileRepositoryProvider = Provider<ProfileRepository>((ref) {
  return ProfileRepository(ref.watch(dioProvider));
});

class ProfileRepository {
  ProfileRepository(this._dio);

  final Dio _dio;

  Future<Map<String, dynamic>> getProfile() async {
    final res = await _dio.get<Map<String, dynamic>>('auth/profile/');
    final data = Map<String, dynamic>.from(res.data!);
    try {
      await HiveBoxes.cacheProfile(data);
    } catch (_) {}
    return data;
  }

  Map<String, dynamic>? cachedProfile() => HiveBoxes.readProfile();

  Future<Map<String, dynamic>> updateProfile(Map<String, dynamic> body) async {
    final res = await _dio.patch<Map<String, dynamic>>('auth/profile/', data: body);
    final data = Map<String, dynamic>.from(res.data!);
    await HiveBoxes.cacheProfile(data);
    return data;
  }
}
