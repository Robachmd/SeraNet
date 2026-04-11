import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../providers/session_provider.dart';
import '../../providers/theme_mode_provider.dart';
import '../../repositories/profile_repository.dart';
import '../../utils/profile_strength.dart';
import '../../widgets/seeker_nav.dart';

class ProfileScreen extends ConsumerStatefulWidget {
  const ProfileScreen({super.key});

  @override
  ConsumerState<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends ConsumerState<ProfileScreen> {
  Map<String, dynamic>? _p;
  bool _loading = true;
  String? _error;
  final _headline = TextEditingController();
  final _bio = TextEditingController();
  final _skills = TextEditingController();
  final _location = TextEditingController();

  @override
  void dispose() {
    _headline.dispose();
    _bio.dispose();
    _skills.dispose();
    _location.dispose();
    super.dispose();
  }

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
      final repo = ref.read(profileRepositoryProvider);
      Map<String, dynamic> data;
      try {
        data = await repo.getProfile();
      } catch (_) {
        data = repo.cachedProfile() ?? {};
      }
      _applyToFields(data);
      setState(() => _p = data);
    } catch (e) {
      setState(() => _error = e.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _applyToFields(Map<String, dynamic> data) {
    _headline.text = '${data['headline'] ?? ''}';
    _bio.text = '${data['bio'] ?? ''}';
    _skills.text = '${data['skills'] ?? ''}';
    _location.text = '${data['location'] ?? ''}';
  }

  Future<void> _save() async {
    try {
      final data = await ref.read(profileRepositoryProvider).updateProfile({
        'headline': _headline.text.trim(),
        'bio': _bio.text.trim(),
        'skills': _skills.text.trim(),
        'location': _location.text.trim(),
      });
      setState(() => _p = data);
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Profile updated')));
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('$e')));
    }
  }

  @override
  Widget build(BuildContext context) {
    final pct = _p == null || _p!.isEmpty ? 0 : profileStrengthPercent(_p!);
    final themeMode = ref.watch(themeModeProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Profile')),
      bottomNavigationBar: const SeekerNavBar(index: 3),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                Text('Profile strength', style: Theme.of(context).textTheme.titleMedium),
                const SizedBox(height: 8),
                ClipRRect(
                  borderRadius: BorderRadius.circular(8),
                  child: LinearProgressIndicator(value: pct / 100, minHeight: 10),
                ),
                const SizedBox(height: 4),
                Text('$pct% complete'),
                if (_error != null) ...[
                  const SizedBox(height: 8),
                  Text(_error!, style: TextStyle(color: Theme.of(context).colorScheme.error)),
                ],
                const Divider(height: 32),
                TextField(controller: _headline, decoration: const InputDecoration(labelText: 'Headline')),
                const SizedBox(height: 12),
                TextField(controller: _location, decoration: const InputDecoration(labelText: 'Location')),
                const SizedBox(height: 12),
                TextField(controller: _skills, decoration: const InputDecoration(labelText: 'Skills (comma separated)')),
                const SizedBox(height: 12),
                TextField(controller: _bio, maxLines: 5, decoration: const InputDecoration(labelText: 'Bio')),
                const SizedBox(height: 20),
                FilledButton(onPressed: _save, child: const Text('Save')),
                const Divider(height: 32),
                SwitchListTile(
                  title: const Text('Dark mode'),
                  subtitle: const Text('Easier on eyes at night, saves a bit of OLED power'),
                  value: themeMode == ThemeMode.dark,
                  onChanged: (v) {
                    if (v) {
                      ref.read(themeModeProvider.notifier).setDark();
                    } else {
                      ref.read(themeModeProvider.notifier).setLight();
                    }
                  },
                ),
                ListTile(
                  leading: const Icon(Icons.palette_outlined),
                  title: const Text('Use system theme'),
                  onTap: () => ref.read(themeModeProvider.notifier).setSystem(),
                ),
                const Divider(height: 32),
                ListTile(
                  leading: const Icon(Icons.logout),
                  title: const Text('Log out'),
                  onTap: () async {
                    await ref.read(sessionProvider.notifier).logout();
                    if (context.mounted) context.go('/login');
                  },
                ),
              ],
            ),
    );
  }
}
