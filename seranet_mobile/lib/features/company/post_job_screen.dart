import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/config/app_config.dart';
import '../../core/constants/ethiopia.dart';
import '../../models/field_department.dart';
import '../../repositories/company_repository.dart';
import '../../repositories/jobs_repository.dart';

class PostJobScreen extends ConsumerStatefulWidget {
  const PostJobScreen({super.key});

  @override
  ConsumerState<PostJobScreen> createState() => _PostJobScreenState();
}

class _PostJobScreenState extends ConsumerState<PostJobScreen> {
  final _title = TextEditingController();
  final _desc = TextEditingController();
  final _req = TextEditingController();
  final _salaryMin = TextEditingController();
  final _salaryMax = TextEditingController();
  final _payRef = TextEditingController();

  List<FieldItem> _fields = [];
  List<DepartmentItem> _depts = [];
  FieldItem? _field;
  DepartmentItem? _dept;
  String _level = 'mid';
  String _emp = 'full_time';
  String _mode = 'onsite';
  String _location = 'Addis Ababa';
  String _salaryType = 'monthly';
  bool _salaryVisible = true;
  bool _featured = false;
  String _payMethod = 'cbe_birr';
  bool _loading = true;
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _boot());
  }

  @override
  void dispose() {
    _title.dispose();
    _desc.dispose();
    _req.dispose();
    _salaryMin.dispose();
    _salaryMax.dispose();
    _payRef.dispose();
    super.dispose();
  }

  Future<void> _boot() async {
    final fields = await ref.read(jobsRepositoryProvider).fields();
    setState(() {
      _fields = fields;
      _field = fields.isNotEmpty ? fields.first : null;
      _loading = false;
    });
    if (_field != null) await _loadDepts(_field!.slug);
  }

  Future<void> _loadDepts(String slug) async {
    final d = await ref.read(jobsRepositoryProvider).departments(slug);
    setState(() {
      _depts = d;
      _dept = d.isNotEmpty ? d.first : null;
    });
  }

  Future<void> _submit() async {
    if (_field == null || _dept == null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Select field and department')));
      return;
    }
    setState(() => _busy = true);
    try {
      final smin = int.tryParse(_salaryMin.text.trim());
      final smax = int.tryParse(_salaryMax.text.trim());
      final body = <String, dynamic>{
        'title': _title.text.trim(),
        'field': _field!.id,
        'department': _dept!.id,
        'level': _level,
        'employment_type': _emp,
        'work_mode': _mode,
        'salary_visible': _salaryVisible,
        if (smin != null) 'salary_min': smin,
        if (smax != null) 'salary_max': smax,
        'salary_type': _salaryType,
        'location': _location,
        'description': _desc.text.trim(),
        'requirements': _req.text.trim(),
        'is_featured': _featured,
        'featured_payment_method': _featured ? _payMethod : '',
        'featured_payment_ref': _featured ? _payRef.text.trim() : '',
        'expires_at': DateTime.now().toUtc().add(const Duration(days: 30)).toIso8601String(),
      };
      await ref.read(companyRepositoryProvider).createJob(body);
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(_featured ? 'Job posted. Featured: pay ${AppConfig.featuredJobPriceEtb} ETB (verify with admin).' : 'Job posted')),
      );
      context.pop();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Scaffold(body: Center(child: CircularProgressIndicator()));
    return Scaffold(
      appBar: AppBar(title: const Text('Post job')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text('Featured listing: ${AppConfig.featuredJobPriceEtb} ETB', style: Theme.of(context).textTheme.titleSmall),
          SwitchListTile(
            title: const Text('Featured job'),
            subtitle: const Text('Priority in feed + badge after payment verified'),
            value: _featured,
            onChanged: (v) => setState(() => _featured = v),
          ),
          if (_featured) ...[
            DropdownButtonFormField<String>(
              value: _payMethod,
              decoration: const InputDecoration(labelText: 'Payment method'),
              items: kPaymentMethods.map((e) => DropdownMenuItem(value: e.key, child: Text(e.value))).toList(),
              onChanged: (v) => setState(() => _payMethod = v ?? 'cbe_birr'),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _payRef,
              decoration: const InputDecoration(labelText: 'Transaction / reference ID'),
            ),
            const Divider(height: 24),
          ],
          TextField(controller: _title, decoration: const InputDecoration(labelText: 'Job title')),
          const SizedBox(height: 12),
          DropdownButtonFormField<FieldItem>(
            value: _fields.contains(_field) ? _field : null,
            decoration: const InputDecoration(labelText: 'Field'),
            items: _fields.map((f) => DropdownMenuItem(value: f, child: Text(f.name))).toList(),
            onChanged: (f) async {
              setState(() => _field = f);
              if (f != null) await _loadDepts(f.slug);
            },
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<DepartmentItem>(
            value: _depts.contains(_dept) ? _dept : null,
            decoration: const InputDecoration(labelText: 'Department'),
            items: _depts.map((d) => DropdownMenuItem(value: d, child: Text(d.name))).toList(),
            onChanged: (d) => setState(() => _dept = d),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            value: _level,
            decoration: const InputDecoration(labelText: 'Level'),
            items: const [
              DropdownMenuItem(value: 'entry', child: Text('Entry')),
              DropdownMenuItem(value: 'junior', child: Text('Junior')),
              DropdownMenuItem(value: 'mid', child: Text('Mid')),
              DropdownMenuItem(value: 'senior', child: Text('Senior')),
              DropdownMenuItem(value: 'expert', child: Text('Expert')),
            ],
            onChanged: (v) => setState(() => _level = v ?? 'mid'),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            value: _emp,
            decoration: const InputDecoration(labelText: 'Employment type'),
            items: const [
              DropdownMenuItem(value: 'full_time', child: Text('Full-time')),
              DropdownMenuItem(value: 'part_time', child: Text('Part-time')),
              DropdownMenuItem(value: 'contract', child: Text('Contract')),
              DropdownMenuItem(value: 'internship', child: Text('Internship')),
              DropdownMenuItem(value: 'temporary', child: Text('Temporary')),
            ],
            onChanged: (v) => setState(() => _emp = v ?? 'full_time'),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            value: _mode,
            decoration: const InputDecoration(labelText: 'Work mode'),
            items: const [
              DropdownMenuItem(value: 'onsite', child: Text('On-site')),
              DropdownMenuItem(value: 'remote', child: Text('Remote')),
              DropdownMenuItem(value: 'hybrid', child: Text('Hybrid')),
            ],
            onChanged: (v) => setState(() => _mode = v ?? 'onsite'),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            value: _location,
            decoration: const InputDecoration(labelText: 'City'),
            items: kEthiopianCities.map((e) => DropdownMenuItem(value: e.key, child: Text(e.value))).toList(),
            onChanged: (v) => setState(() => _location = v ?? 'Addis Ababa'),
          ),
          const SizedBox(height: 12),
          SwitchListTile(
            title: const Text('Show salary publicly'),
            value: _salaryVisible,
            onChanged: (v) => setState(() => _salaryVisible = v),
          ),
          Row(
            children: [
              Expanded(child: TextField(controller: _salaryMin, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Min ETB'))),
              const SizedBox(width: 8),
              Expanded(child: TextField(controller: _salaryMax, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Max ETB'))),
            ],
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            value: _salaryType,
            decoration: const InputDecoration(labelText: 'Salary type'),
            items: const [
              DropdownMenuItem(value: 'monthly', child: Text('Monthly')),
              DropdownMenuItem(value: 'yearly', child: Text('Yearly')),
              DropdownMenuItem(value: 'hourly', child: Text('Hourly')),
              DropdownMenuItem(value: 'project', child: Text('Per project')),
            ],
            onChanged: (v) => setState(() => _salaryType = v ?? 'monthly'),
          ),
          const SizedBox(height: 12),
          TextField(controller: _desc, maxLines: 6, decoration: const InputDecoration(labelText: 'Description')),
          const SizedBox(height: 12),
          TextField(controller: _req, maxLines: 4, decoration: const InputDecoration(labelText: 'Requirements (optional)')),
          const SizedBox(height: 24),
          FilledButton(
            onPressed: _busy ? null : _submit,
            child: _busy ? const SizedBox(width: 22, height: 22, child: CircularProgressIndicator(strokeWidth: 2)) : const Text('Publish'),
          ),
        ],
      ),
    );
  }
}
