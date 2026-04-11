class FieldItem {
  FieldItem({required this.id, required this.name, required this.slug, required this.jobCount, this.icon});

  final int id;
  final String name;
  final String slug;
  final int jobCount;
  final String? icon;

  factory FieldItem.fromJson(Map<String, dynamic> j) {
    return FieldItem(
      id: j['id'] as int,
      name: j['name'] as String? ?? '',
      slug: j['slug'] as String? ?? '',
      jobCount: j['job_count'] as int? ?? 0,
      icon: j['icon'] as String?,
    );
  }
}

class DepartmentItem {
  DepartmentItem({
    required this.id,
    required this.name,
    required this.slug,
    required this.field,
    required this.jobCount,
  });

  final int id;
  final String name;
  final String slug;
  final int field;
  final int jobCount;

  factory DepartmentItem.fromJson(Map<String, dynamic> j) {
    return DepartmentItem(
      id: j['id'] as int,
      name: j['name'] as String? ?? '',
      slug: j['slug'] as String? ?? '',
      field: j['field'] as int? ?? 0,
      jobCount: j['job_count'] as int? ?? 0,
    );
  }
}
