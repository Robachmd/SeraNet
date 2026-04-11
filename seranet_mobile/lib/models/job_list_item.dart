class JobListItem {
  JobListItem({
    required this.id,
    required this.title,
    required this.companyName,
    required this.location,
    required this.salaryDisplay,
    required this.workMode,
    required this.employmentType,
    required this.level,
    required this.isFeatured,
    required this.isVerified,
    required this.createdAt,
    this.companySlug,
    this.fieldName,
    this.departmentName,
  });

  final int id;
  final String title;
  final String companyName;
  final String? companySlug;
  final String location;
  final String salaryDisplay;
  final String workMode;
  final String employmentType;
  final String level;
  final bool isFeatured;
  final bool isVerified;
  final String? createdAt;
  final String? fieldName;
  final String? departmentName;

  factory JobListItem.fromJson(Map<String, dynamic> j) {
    return JobListItem(
      id: j['id'] as int,
      title: j['title'] as String? ?? '',
      companyName: j['company_name'] as String? ?? '',
      companySlug: j['company_slug'] as String?,
      location: j['location'] as String? ?? '',
      salaryDisplay: j['salary_display'] as String? ?? '',
      workMode: j['work_mode'] as String? ?? '',
      employmentType: j['employment_type'] as String? ?? '',
      level: j['level'] as String? ?? '',
      isFeatured: j['is_featured'] as bool? ?? false,
      isVerified: j['is_verified'] as bool? ?? false,
      createdAt: j['created_at'] as String?,
      fieldName: j['field_name'] as String?,
      departmentName: j['department_name'] as String?,
    );
  }
}
