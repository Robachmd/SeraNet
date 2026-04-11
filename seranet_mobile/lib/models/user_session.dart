class UserSession {
  UserSession({required this.email, required this.role, required this.access, required this.refresh});

  final String email;
  final String role;
  final String access;
  final String refresh;

  bool get isSeeker => role == 'job_seeker';
  bool get isCompany => role == 'company';
}
