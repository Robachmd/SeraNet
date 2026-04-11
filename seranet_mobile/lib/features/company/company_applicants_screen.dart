import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../models/application_item.dart';
import '../../repositories/applications_repository.dart';

class CompanyApplicantsScreen extends ConsumerStatefulWidget {
  const CompanyApplicantsScreen({super.key, required this.jobId});

  final int jobId;

  @override
  ConsumerState<CompanyApplicantsScreen> createState() => _CompanyApplicantsScreenState();
}

class _CompanyApplicantsScreenState extends ConsumerState<CompanyApplicantsScreen> {
  List<ApplicationItem> _items = [];
  bool _loading = true;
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
    });
    try {
      final list = await ref.read(applicationsRepositoryProvider).jobApplicants(widget.jobId);
      setState(() => _items = list);
    } catch (e) {
      setState(() => _error = e.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _setStatus(ApplicationItem a, String status) async {
    try {
      await ref.read(applicationsRepositoryProvider).updateApplicationStatus(a.id, status);
      await _load();
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Status updated')));
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Applicants')),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Padding(padding: const EdgeInsets.all(24), child: Text(_error!)))
              : _items.isEmpty
                  ? const Center(child: Text('No applications yet.'))
                  : ListView.builder(
                      padding: const EdgeInsets.all(12),
                      itemCount: _items.length,
                      itemBuilder: (_, i) {
                        final a = _items[i];
                        return Card(
                          child: Padding(
                            padding: const EdgeInsets.all(12),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text('Application #${a.id}', style: Theme.of(context).textTheme.titleMedium),
                                const SizedBox(height: 4),
                                Text(a.job.title, style: Theme.of(context).textTheme.bodySmall),
                                if ((a.coverLetter ?? '').isNotEmpty) ...[
                                  const SizedBox(height: 8),
                                  Text(a.coverLetter!, style: Theme.of(context).textTheme.bodyMedium),
                                ],
                                const SizedBox(height: 12),
                                Row(
                                  children: [
                                    const Text('Status:'),
                                    const SizedBox(width: 8),
                                    DropdownButton<String>(
                                      value: a.status,
                                      items: const [
                                        DropdownMenuItem(value: 'applied', child: Text('Applied')),
                                        DropdownMenuItem(value: 'pending', child: Text('Under review')),
                                        DropdownMenuItem(value: 'accepted', child: Text('Accepted')),
                                        DropdownMenuItem(value: 'rejected', child: Text('Rejected')),
                                      ],
                                      onChanged: (v) {
                                        if (v != null && v != a.status) _setStatus(a, v);
                                      },
                                    ),
                                  ],
                                ),
                              ],
                            ),
                          ),
                        );
                      },
                    ),
    );
  }
}
