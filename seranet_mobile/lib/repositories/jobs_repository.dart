import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/api/dio_client.dart';
import '../core/storage/hive_boxes.dart';
import '../models/field_department.dart';
import '../models/job_detail.dart';
import '../models/job_list_item.dart';
import '../models/paginated.dart';

final jobsRepositoryProvider = Provider<JobsRepository>((ref) {
  return JobsRepository(ref.watch(dioProvider));
});

class JobQuery {
  JobQuery({
    this.search,
    this.fieldId,
    this.departmentId,
    this.level,
    this.employmentType,
    this.workMode,
    this.location,
    this.salaryMin,
    this.salaryMax,
    this.ordering = '-created_at',
  });

  final String? search;
  final int? fieldId;
  final int? departmentId;
  final String? level;
  final String? employmentType;
  final String? workMode;
  final String? location;
  final int? salaryMin;
  final int? salaryMax;
  final String ordering;

  Map<String, dynamic> toParams(int page) {
    final m = <String, dynamic>{'page': page, 'ordering': ordering};
    if (search != null && search!.isNotEmpty) m['search'] = search;
    if (fieldId != null) m['field'] = fieldId;
    if (departmentId != null) m['department'] = departmentId;
    if (level != null && level!.isNotEmpty) m['level'] = level;
    if (employmentType != null && employmentType!.isNotEmpty) m['employment_type'] = employmentType;
    if (workMode != null && workMode!.isNotEmpty) m['work_mode'] = workMode;
    if (location != null && location!.isNotEmpty) m['location'] = location;
    if (salaryMin != null) m['salary_min'] = salaryMin;
    if (salaryMax != null) m['salary_max'] = salaryMax;
    return m;
  }

  String cacheKey() => toParams(1).toString();
}

class JobsRepository {
  JobsRepository(this._dio);

  final Dio _dio;

  Future<Paginated<JobListItem>> fetchJobs(JobQuery q, {int page = 1}) async {
    final res = await _dio.get<Map<String, dynamic>>('jobs/', queryParameters: q.toParams(page));
    final data = res.data!;
    final results = (data['results'] as List<dynamic>).map((e) => JobListItem.fromJson(e as Map<String, dynamic>)).toList();
    final p = Paginated<JobListItem>(
      count: data['count'] as int? ?? results.length,
      nextUrl: data['next'] as String?,
      results: results,
    );
    try {
      await HiveBoxes.cacheJobsFeed(q.cacheKey(), results.map((e) => _jobToMap(e)).toList());
    } catch (_) {}
    return p;
  }

  Map<String, dynamic> _jobToMap(JobListItem j) => {
        'id': j.id,
        'title': j.title,
        'company_name': j.companyName,
        'company_slug': j.companySlug,
        'location': j.location,
        'salary_display': j.salaryDisplay,
        'work_mode': j.workMode,
        'employment_type': j.employmentType,
        'level': j.level,
        'is_featured': j.isFeatured,
        'is_verified': j.isVerified,
        'created_at': j.createdAt,
        'field_name': j.fieldName,
        'department_name': j.departmentName,
      };

  List<JobListItem>? readCachedFeed(JobQuery q) {
    final raw = HiveBoxes.readJobsFeed(q.cacheKey());
    if (raw == null) return null;
    return raw.map(JobListItem.fromJson).toList();
  }

  Future<JobDetail> jobDetail(int id) async {
    final res = await _dio.get<Map<String, dynamic>>('jobs/$id/');
    return JobDetail.fromJson(res.data!);
  }

  Future<List<FieldItem>> fields() async {
    final res = await _dio.get<List<dynamic>>('jobs/fields/');
    return res.data!.map((e) => FieldItem.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<List<DepartmentItem>> departments(String fieldSlug) async {
    final res = await _dio.get<List<dynamic>>('jobs/fields/$fieldSlug/departments/');
    return res.data!.map((e) => DepartmentItem.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<List<JobListItem>> recommendations() async {
    final res = await _dio.get<List<dynamic>>('jobs/recommendations/');
    return res.data!.map((e) => JobListItem.fromJson(e as Map<String, dynamic>)).toList();
  }
}
