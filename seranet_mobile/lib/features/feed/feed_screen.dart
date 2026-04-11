import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/storage/hive_boxes.dart';
import '../../models/job_list_item.dart';
import '../../providers/job_query_provider.dart';
import '../../repositories/applications_repository.dart';
import '../../repositories/jobs_repository.dart';
import '../../widgets/seeker_nav.dart';
import 'tiktok_job_card.dart';

class FeedScreen extends ConsumerStatefulWidget {
  const FeedScreen({super.key});

  @override
  ConsumerState<FeedScreen> createState() => _FeedScreenState();
}

class _FeedScreenState extends ConsumerState<FeedScreen> {
  final _pageController = PageController();
  final List<JobListItem> _jobs = [];
  int _page = 1;
  bool _loading = true;
  bool _hasMore = true;
  String? _error;
  bool _recommend = false;
  bool _hideSalary = HiveBoxes.hideSalary;

  @override
  void initState() {
    super.initState();
    _bootstrap();
  }

  @override
  void dispose() {
    _pageController.dispose();
    super.dispose();
  }

  Future<void> _bootstrap() async {
    final q = ref.read(jobFiltersProvider);
    final repo = ref.read(jobsRepositoryProvider);
    final cached = repo.readCachedFeed(q);
    if (cached != null && cached.isNotEmpty) {
      setState(() {
        _jobs
          ..clear()
          ..addAll(cached);
        _loading = false;
      });
    }
    await _refresh();
  }

  Future<void> _refresh() async {
    setState(() {
      _loading = true;
      _error = null;
      _page = 1;
      _hasMore = true;
    });
    try {
      final repo = ref.read(jobsRepositoryProvider);
      if (_recommend) {
        final list = await repo.recommendations();
        setState(() {
          _jobs
            ..clear()
            ..addAll(list);
          _hasMore = false;
        });
      } else {
        final q = ref.read(jobFiltersProvider);
        final p = await repo.fetchJobs(q, page: 1);
        setState(() {
          _jobs
            ..clear()
            ..addAll(p.results);
          _hasMore = p.hasMore;
        });
      }
    } catch (e) {
      setState(() => _error = e.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _loadMore() async {
    if (_recommend || !_hasMore || _loading) return;
    final repo = ref.read(jobsRepositoryProvider);
    final q = ref.read(jobFiltersProvider);
    try {
      final next = await repo.fetchJobs(q, page: _page + 1);
      if (next.results.isEmpty) {
        setState(() => _hasMore = false);
        return;
      }
      setState(() {
        _page++;
        _jobs.addAll(next.results);
        _hasMore = next.hasMore;
      });
    } catch (_) {}
  }

  Future<void> _onSwipeSave(JobListItem j) async {
    try {
      await ref.read(applicationsRepositoryProvider).toggleSave(j.id);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Saved')));
      }
    } catch (_) {}
  }

  void _onSwipeSkip() {
    final i = _pageController.page?.round() ?? 0;
    if (i < _jobs.length - 1) {
      _pageController.nextPage(duration: const Duration(milliseconds: 220), curve: Curves.easeOut);
    }
  }

  @override
  Widget build(BuildContext context) {
    ref.listen(jobFiltersProvider, (_, __) {
      _refresh();
    });

    return Scaffold(
      extendBodyBehindAppBar: true,
      appBar: AppBar(
        backgroundColor: Theme.of(context).colorScheme.surface.withValues(alpha: 0.88),
        title: const Text('SeraNet'),
        actions: [
          IconButton(
            tooltip: 'Filters',
            onPressed: () => context.push('/feed/filters'),
            icon: const Icon(Icons.tune),
          ),
          IconButton(
            tooltip: _recommend ? 'All jobs' : 'For you',
            onPressed: () async {
              setState(() => _recommend = !_recommend);
              await _refresh();
            },
            icon: Icon(_recommend ? Icons.explore : Icons.auto_awesome),
          ),
          IconButton(
            tooltip: _hideSalary ? 'Show salary' : 'Hide salary',
            onPressed: () async {
              setState(() => _hideSalary = !_hideSalary);
              await HiveBoxes.setHideSalary(_hideSalary);
            },
            icon: Icon(_hideSalary ? Icons.money_off : Icons.payments_outlined),
          ),
        ],
      ),
      bottomNavigationBar: const SeekerNavBar(index: 0),
      body: SafeArea(
        child: _loading && _jobs.isEmpty
            ? const Center(child: CircularProgressIndicator())
            : _error != null && _jobs.isEmpty
                ? Center(
                    child: Padding(
                      padding: const EdgeInsets.all(24),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Text(_error!, textAlign: TextAlign.center),
                          const SizedBox(height: 16),
                          FilledButton(onPressed: _refresh, child: const Text('Retry')),
                        ],
                      ),
                    ),
                  )
                : _jobs.isEmpty
                    ? const Center(child: Text('No jobs yet. Pull filters or check back later.'))
                    : PageView.builder(
                        scrollDirection: Axis.vertical,
                        controller: _pageController,
                        itemCount: _jobs.length,
                        onPageChanged: (idx) {
                          if (idx >= _jobs.length - 3) _loadMore();
                        },
                        itemBuilder: (context, i) {
                          final j = _jobs[i];
                          return TikTokJobCard(
                            job: j,
                            hideSalary: _hideSalary,
                            onOpen: () => context.push('/feed/job/${j.id}'),
                            onQuickApply: () => context.push('/feed/job/${j.id}'),
                            onSwipeRight: () => _onSwipeSave(j),
                            onSwipeLeft: _onSwipeSkip,
                          );
                        },
                      ),
      ),
    );
  }
}
