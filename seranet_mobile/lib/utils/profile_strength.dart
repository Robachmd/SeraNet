/// Mirrors backend `Profile.profile_strength` checks (subset using API fields only).
int profileStrengthPercent(Map<String, dynamic> p) {
  bool has(String k) {
    final v = p[k];
    if (v == null) return false;
    if (v is String) return v.trim().isNotEmpty;
    return true;
  }

  final checks = <bool>[
    has('full_name'),
    has('headline'),
    has('photo'),
    has('bio'),
    has('skills'),
    has('location'),
    has('phone'),
    has('cv'),
    has('experience_level'),
    has('languages'),
    has('github_url') || has('linkedin_url') || has('portfolio_url'),
  ];
  final done = checks.where((e) => e).length;
  return ((done / checks.length) * 100).round();
}
