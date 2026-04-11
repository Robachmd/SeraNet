import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/api/dio_client.dart';
import '../models/application_item.dart';
import '../models/job_list_item.dart';

final applicationsRepositoryProvider = Provider<ApplicationsRepository>((ref) {
  return ApplicationsRepository(ref.watch(dioProvider));
});

class ApplicationsRepository {
  ApplicationsRepository(this._dio);

  final Dio _dio;

  Future<List<ApplicationItem>> myApplications() async {
    final res = await _dio.get<Map<String, dynamic>>('applications/');
    final results = res.data!['results'] as List<dynamic>? ?? [];
    return results.map((e) => ApplicationItem.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<List<ApplicationItem>> savedJobs() async {
    final res = await _dio.get<Map<String, dynamic>>('applications/saved/');
    final results = res.data!['results'] as List<dynamic>? ?? [];
    return results.map((e) {
      final m = e as Map<String, dynamic>;
      final job = m['job'] as Map<String, dynamic>;
      return ApplicationItem(
        id: m['id'] as int,
        status: 'saved',
        createdAt: m['created_at'] as String?,
        coverLetter: null,
        job: JobListItem.fromJson(job),
      );
    }).toList();
  }

  Future<bool> toggleSave(int jobId) async {
    final res = await _dio.post<Map<String, dynamic>>('applications/save/$jobId/');
    return res.data?['saved'] as bool? ?? true;
  }

  Future<void> apply(int jobId, {String coverLetter = ''}) async {
    await _dio.post<void>(
      'applications/apply/$jobId/',
      data: {'cover_letter': coverLetter},
    );
  }

  Future<void> updateApplicationStatus(int applicationId, String status) async {
    await _dio.patch<void>('applications/$applicationId/status/', data: {'status': status});
  }

  Future<List<ApplicationItem>> jobApplicants(int jobId) async {
    final res = await _dio.get<Map<String, dynamic>>('applications/job/$jobId/applicants/');
    final results = res.data!['results'] as List<dynamic>? ?? [];
    return results.map((e) => ApplicationItem.fromJson(e as Map<String, dynamic>)).toList();
  }
}
