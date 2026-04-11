import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/api/dio_client.dart';
import '../models/job_list_item.dart';

final companyRepositoryProvider = Provider<CompanyRepository>((ref) {
  return CompanyRepository(ref.watch(dioProvider));
});

class CompanyRepository {
  CompanyRepository(this._dio);

  final Dio _dio;

  Future<Map<String, dynamic>> registerCompany({
    required String name,
    required String email,
    String? website,
    String? description,
  }) async {
    final res = await _dio.post<Map<String, dynamic>>(
      'company/register/',
      data: {
        'name': name,
        'email': email,
        if (website != null && website.isNotEmpty) 'website': website,
        if (description != null && description.isNotEmpty) 'description': description,
      },
    );
    return res.data!;
  }

  Future<Map<String, dynamic>> getProfile() async {
    final res = await _dio.get<Map<String, dynamic>>('company/profile/');
    return res.data!;
  }

  Future<List<JobListItem>> myJobs() async {
    final res = await _dio.get<Map<String, dynamic>>('company/jobs/');
    final results = res.data!['results'] as List<dynamic>? ?? [];
    return results.map((e) => JobListItem.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<Map<String, dynamic>> createJob(Map<String, dynamic> body) async {
    final res = await _dio.post<Map<String, dynamic>>('jobs/create/', data: body);
    return res.data!;
  }
}
