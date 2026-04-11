import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/constants/ethiopia.dart';
import '../../models/field_department.dart';
import '../../providers/job_query_provider.dart';
import '../../repositories/jobs_repository.dart';

class FiltersScreen extends ConsumerStatefulWidget {
  const FiltersScreen({super.key});

  @override
  ConsumerState<FiltersScreen> createState() => _FiltersScreenState();
}

class _FiltersScreenState extends ConsumerState<FiltersScreen> {
  List<FieldItem> _fields = [];
  List<DepartmentItem> _depts = [];
  FieldItem? _field;
  DepartmentItem? _dept;
  String? _level;
  String? _emp;
  String? _mode;
  String? _location;
  final _salaryMin = TextEditingController();
  final _salaryMax = TextEditingController();
  final _search = TextEditingController();
  bool _loading = true;

  @override
  void dispose() {
    _salaryMin.dispose();
    _salaryMax.dispose();
    _search.dispose();
    super.dispose();
  }

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) async {
      if (!mounted) return;
      final cur = ref.read(jobFiltersProvider);
      _search.text = cur.search ?? '';
      _level = cur.level;
      _emp = cur.employmentType;
      _mode = cur.workMode;
      _location = cur.location;
      if (cur.salaryMin != null) _salaryMin.text = '${cur.salaryMin}';
      if (cur.salaryMax != null) _salaryMax.text = '${cur.salaryMax}';
      await _loadFields(cur);
    });
  }

  Future<void> _loadFields(JobFilters cur) async {
    try {
      final list = await ref.read(jobsRepositoryProvider).fields();
      FieldItem? field;
      if (cur.fieldId != null) {
        for (final f in list) {
          if (f.id == cur.fieldId) {
            field = f;
            break;
          }
        }
      }
      List<DepartmentItem> depts = [];
      DepartmentItem? dept;
      if (field != null) {
        depts = await ref.read(jobsRepositoryProvider).departments(field.slug);
        if (cur.departmentId != null) {
          for (final d in depts) {
            if (d.id == cur.departmentId) {
              dept = d;
              break;
            }
          }
        }
      }
      if (!mounted) return;
      setState(() {
        _fields = list;
        _field = field;
        _depts = depts;
        _dept = dept;
        _loading = false;
      });
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _loadDepts(String slug) async {
    final list = await ref.read(jobsRepositoryProvider).departments(slug);
    if (!mounted) return;
    setState(() {
      _depts = list;
      _dept = null;
    });
  }

  void _apply() {
    final smin = int.tryParse(_salaryMin.text.trim());
    final smax = int.tryParse(_salaryMax.text.trim());
    final next = JobFilters(
      search: _search.text.trim().isEmpty ? null : _search.text.trim(),
      fieldId: _field?.id,
      departmentId: _dept?.id,
      level: _level,
      employmentType: _emp,
      workMode: _mode,
      location: _location,
      salaryMin: smin,
      salaryMax: smax,
    );
    ref.read(jobFiltersProvider.notifier).replace(next);
    context.pop();
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Scaffold(body: Center(child: CircularProgressIndicator()));
    return Scaffold(
      appBar: AppBar(title: const Text('Smart filters')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          TextField(controller: _search, decoration: const InputDecoration(labelText: 'Search')),
          const SizedBox(height: 12),
          DropdownButtonFormField<FieldItem>(
            value: _field != null && _fields.contains(_field) ? _field : null,
            decoration: const InputDecoration(labelText: 'Field'),
            items: _fields.map((f) => DropdownMenuItem(value: f, child: Text(f.name))).toList(),
            onChanged: (f) async {
              setState(() => _field = f);
              if (f != null) {
                await _loadDepts(f.slug);
              } else {
                setState(() {
                  _depts = [];
                  _dept = null;
                });
              }
            },
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<DepartmentItem>(
            value: _dept != null && _depts.contains(_dept) ? _dept : null,
            decoration: const InputDecoration(labelText: 'Department'),
            items: _depts.map((d) => DropdownMenuItem(value: d, child: Text(d.name))).toList(),
            onChanged: (d) => setState(() => _dept = d),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            value: _level,
            decoration: const InputDecoration(labelText: 'Level'),
            items: const [
              DropdownMenuItem(value: null, child: Text('Any')),
              DropdownMenuItem(value: 'entry', child: Text('Entry')),
              DropdownMenuItem(value: 'junior', child: Text('Junior')),
              DropdownMenuItem(value: 'mid', child: Text('Mid')),
              DropdownMenuItem(value: 'senior', child: Text('Senior')),
              DropdownMenuItem(value: 'expert', child: Text('Expert')),
            ],
            onChanged: (v) => setState(() => _level = v),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            value: _emp,
            decoration: const InputDecoration(labelText: 'Employment type'),
            items: const [
              DropdownMenuItem(value: null, child: Text('Any')),
              DropdownMenuItem(value: 'full_time', child: Text('Full-time')),
              DropdownMenuItem(value: 'part_time', child: Text('Part-time')),
              DropdownMenuItem(value: 'contract', child: Text('Contract')),
              DropdownMenuItem(value: 'internship', child: Text('Internship')),
              DropdownMenuItem(value: 'temporary', child: Text('Temporary')),
            ],
            onChanged: (v) => setState(() => _emp = v),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            value: _mode,
            decoration: const InputDecoration(labelText: 'Work mode'),
            items: const [
              DropdownMenuItem(value: null, child: Text('Any')),
              DropdownMenuItem(value: 'onsite', child: Text('On-site')),
              DropdownMenuItem(value: 'remote', child: Text('Remote')),
              DropdownMenuItem(value: 'hybrid', child: Text('Hybrid')),
            ],
            onChanged: (v) => setState(() => _mode = v),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            value: _location,
            decoration: const InputDecoration(labelText: 'City'),
            items: [
              const DropdownMenuItem<String>(value: null, child: Text('Any')),
              ...kEthiopianCities.map(
                (e) => DropdownMenuItem(value: e.key, child: Text(e.value)),
              ),
            ],
            onChanged: (v) => setState(() => _location = v),
          ),
          const SizedBox(height: 12),
          Row(
            children: [
              Expanded(
                child: TextField(
                  controller: _salaryMin,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(labelText: 'Min salary (ETB)'),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: TextField(
                  controller: _salaryMax,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(labelText: 'Max salary (ETB)'),
                ),
              ),
            ],
          ),
          const SizedBox(height: 24),
          FilledButton(onPressed: _apply, child: const Text('Apply filters')),
          const SizedBox(height: 8),
          OutlinedButton(
            onPressed: () {
              ref.read(jobFiltersProvider.notifier).reset();
              context.pop();
            },
            child: const Text('Reset'),
          ),
        ],
      ),
    );
  }
}
