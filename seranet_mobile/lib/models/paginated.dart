class Paginated<T> {
  Paginated({required this.count, required this.nextUrl, required this.results});

  final int count;
  final String? nextUrl;
  final List<T> results;

  bool get hasMore => nextUrl != null && nextUrl!.isNotEmpty;
}
