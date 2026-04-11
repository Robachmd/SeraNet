import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../models/job_list_item.dart';
import '../../providers/session_provider.dart';
import '../../repositories/company_repository.dart';

class CompanyHomeScreen extends ConsumerStatefulWidget {
  const CompanyHomeScreen({super.key});

  @override
  ConsumerState<CompanyHomeScreen> createState() => _CompanyHomeScreenState();
}

class _CompanyHomeScreenState extends ConsumerState<CompanyHomeScreen> {
  bool _loading = true;
  bool _needsProfile = false;
  List<JobListItem> _jobs = [];
  String? _error;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _load());
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
      _needsProfile = false;
    });
    final repo = ref.read(companyRepositoryProvider);
    try {
      await repo.getProfile();
      final jobs = await repo.myJobs();
      setState(() => _jobs = jobs);
    } on DioException catch (e) {
      if (e.response?.statusCode == 404) {
        setState(() => _needsProfile = true);
      } else {
        setState(() => _error = e.message);
      }
    } catch (e) {
      setState(() => _error = e.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Company'),
        actions: [
          IconButton(onPressed: _load, icon: const Icon(Icons.refresh)),
          IconButton(
            icon: const Icon(Icons.logout),
            onPressed: () async {
              await ref.read(sessionProvider.notifier).logout();
              if (context.mounted) context.go('/login');
            },
          ),
        ],
      ),
      floatingActionButton: _needsProfile
          ? null
          : FloatingActionButton.extended(
              onPressed: () => context.push('/company/post'),
              icon: const Icon(Icons.add),
              label: const Text('Post job'),
            ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _needsProfile
              ? Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        const Text('Create your company profile to post jobs and hire talent.'),
                        const SizedBox(height: 16),
                        FilledButton(
                          onPressed: () => context.push('/company/register'),
                          child: const Text('Register company'),
                        ),
                      ],
                    ),
                  ),
                )
              : _error != null
                  ? Center(child: Text(_error!))
                  : RefreshIndicator(
                      onRefresh: _load,
                      child: _jobs.isEmpty
                          ? ListView(
                              children: const [
                                SizedBox(height: 80),
                                Center(child: Text('No listings yet. Tap Post job.')),
                              ],
                            )
                          : ListView.separated(
                              padding: const EdgeInsets.all(12),
                              itemCount: _jobs.length,
                              separatorBuilder: (_, __) => const SizedBox(height: 8),
                              itemBuilder: (_, i) {
                                final j = _jobs[i];
                                return Card(
                                  child: ListTile(
                                    title: Text(j.title),
                                    subtitle: Text('${j.location} · ${j.salaryDisplay}'),
                                    trailing: j.isFeatured ? const Icon(Icons.star, color: Colors.amber) : null,
                                    onTap: () => context.push('/company/job/${j.id}/applicants'),
                                  ),
                                );
                              },
                            ),
                    ),
    );
  }
}
