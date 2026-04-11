import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../repositories/jobs_repository.dart';

/// Global filter state for job feed (Django `JobFilter` query params).
class JobFilters extends JobQuery {
  JobFilters({
    super.search,
    super.fieldId,
    super.departmentId,
    super.level,
    super.employmentType,
    super.workMode,
    super.location,
    super.salaryMin,
    super.salaryMax,
    super.ordering,
  });

  JobFilters copyWith({
    String? search,
    int? fieldId,
    int? departmentId,
    String? level,
    String? employmentType,
    String? workMode,
    String? location,
    int? salaryMin,
    int? salaryMax,
    String? ordering,
    bool clearField = false,
    bool clearDepartment = false,
    bool clearLocation = false,
    bool clearSalary = false,
  }) {
    return JobFilters(
      search: search ?? this.search,
      fieldId: clearField ? null : (fieldId ?? this.fieldId),
      departmentId: clearDepartment ? null : (departmentId ?? this.departmentId),
      level: level ?? this.level,
      employmentType: employmentType ?? this.employmentType,
      workMode: workMode ?? this.workMode,
      location: clearLocation ? null : (location ?? this.location),
      salaryMin: clearSalary ? null : (salaryMin ?? this.salaryMin),
      salaryMax: clearSalary ? null : (salaryMax ?? this.salaryMax),
      ordering: ordering ?? this.ordering,
    );
  }
}

final jobFiltersProvider = NotifierProvider<JobFiltersNotifier, JobFilters>(JobFiltersNotifier.new);

class JobFiltersNotifier extends Notifier<JobFilters> {
  @override
  JobFilters build() => JobFilters();

  void replace(JobFilters f) => state = f;

  void reset() => state = JobFilters();
}
