class JobDetail {
  JobDetail({
    required this.id,
    required this.title,
    required this.description,
    required this.requirements,
    required this.location,
    required this.salaryDisplay,
    required this.workMode,
    required this.employmentType,
    required this.level,
    required this.isFeatured,
    required this.isVerified,
    this.company,
    this.fieldName,
    this.departmentName,
  });

  final int id;
  final String title;
  final String description;
  final String requirements;
  final String location;
  final String salaryDisplay;
  final String workMode;
  final String employmentType;
  final String level;
  final bool isFeatured;
  final bool isVerified;
  final Map<String, dynamic>? company;
  final String? fieldName;
  final String? departmentName;

  factory JobDetail.fromJson(Map<String, dynamic> j) {
    final field = j['field'] as Map<String, dynamic>?;
    final dept = j['department'] as Map<String, dynamic>?;
    return JobDetail(
      id: j['id'] as int,
      title: j['title'] as String? ?? '',
      description: j['description'] as String? ?? '',
      requirements: j['requirements'] as String? ?? '',
      location: j['location'] as String? ?? '',
      salaryDisplay: j['salary_display'] as String? ?? '',
      workMode: j['work_mode'] as String? ?? '',
      employmentType: j['employment_type'] as String? ?? '',
      level: j['level'] as String? ?? '',
      isFeatured: j['is_featured'] as bool? ?? false,
      isVerified: j['is_verified'] as bool? ?? false,
      company: j['company'] as Map<String, dynamic>?,
      fieldName: field?['name'] as String?,
      departmentName: dept?['name'] as String?,
    );
  }

  String get companyName => company?['name'] as String? ?? '';
  String? get companySlug => company?['slug'] as String?;
}
