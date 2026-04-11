import 'job_list_item.dart';

class ApplicationItem {
  ApplicationItem({
    required this.id,
    required this.status,
    required this.createdAt,
    required this.job,
    this.coverLetter,
  });

  final int id;
  final String status;
  final String? createdAt;
  final String? coverLetter;
  final JobListItem job;

  factory ApplicationItem.fromJson(Map<String, dynamic> j) {
    return ApplicationItem(
      id: j['id'] as int,
      status: j['status'] as String? ?? 'applied',
      createdAt: j['created_at'] as String?,
      coverLetter: j['cover_letter'] as String?,
      job: JobListItem.fromJson(j['job'] as Map<String, dynamic>),
    );
  }
}
