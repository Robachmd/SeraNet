import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:share_plus/share_plus.dart';

import '../../models/job_detail.dart';
import '../../repositories/applications_repository.dart';
import '../../repositories/jobs_repository.dart';

class JobDetailScreen extends ConsumerStatefulWidget {
  const JobDetailScreen({super.key, required this.jobId});

  final int jobId;

  @override
  ConsumerState<JobDetailScreen> createState() => _JobDetailScreenState();
}

class _JobDetailScreenState extends ConsumerState<JobDetailScreen> {
  JobDetail? _job;
  bool _loading = true;
  String? _error;
  final _cover = TextEditingController();

  @override
  void dispose() {
    _cover.dispose();
    super.dispose();
  }

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _load());
  }

  Future<void> _load() async {
    try {
      final j = await ref.read(jobsRepositoryProvider).jobDetail(widget.jobId);
      setState(() {
        _job = j;
        _loading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _loading = false;
      });
    }
  }

  Future<void> _apply() async {
    try {
      await ref.read(applicationsRepositoryProvider).apply(widget.jobId, coverLetter: _cover.text);
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Application sent')));
      context.pop();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
    }
  }

  Future<void> _save() async {
    try {
      final saved = await ref.read(applicationsRepositoryProvider).toggleSave(widget.jobId);
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(saved ? 'Saved' : 'Removed from saved')));
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
    }
  }

  Future<void> _share() async {
    final j = _job;
    if (j == null) return;
    await Share.share('${j.title} · ${j.companyName}\n#SeraNet #EthiopiaJobs');
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Scaffold(body: Center(child: CircularProgressIndicator()));
    if (_error != null || _job == null) {
      return Scaffold(
        appBar: AppBar(title: const Text('Job')),
        body: Center(child: Text(_error ?? 'Not found')),
      );
    }
    final j = _job!;
    return Scaffold(
      appBar: AppBar(
        title: Text(j.title, maxLines: 1, overflow: TextOverflow.ellipsis),
        actions: [
          IconButton(onPressed: _share, icon: const Icon(Icons.share_outlined)),
          IconButton(onPressed: _save, icon: const Icon(Icons.bookmark_add_outlined)),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (j.isFeatured)
            const Chip(avatar: Icon(Icons.star, size: 18), label: Text('Featured · paid boost')),
          Text(j.companyName, style: Theme.of(context).textTheme.titleLarge),
          const SizedBox(height: 8),
          Text('${j.location} · ${j.workMode} · ${j.employmentType}'),
          const SizedBox(height: 8),
          Text(j.salaryDisplay, style: Theme.of(context).textTheme.titleMedium),
          const Divider(height: 32),
          Text('Description', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          Text(j.description),
          if (j.requirements.isNotEmpty) ...[
            const Divider(height: 32),
            Text('Requirements', style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            Text(j.requirements),
          ],
          const Divider(height: 32),
          TextField(
            controller: _cover,
            maxLines: 4,
            decoration: const InputDecoration(
              labelText: 'Cover letter (optional)',
              alignLabelWithHint: true,
            ),
          ),
          const SizedBox(height: 16),
          FilledButton(onPressed: _apply, child: const Text('Submit application')),
        ],
      ),
    );
  }
}
