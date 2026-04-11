import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../models/user_session.dart';
import '../repositories/auth_repository.dart';

final sessionProvider = NotifierProvider<SessionNotifier, UserSession?>(SessionNotifier.new);

class SessionNotifier extends Notifier<UserSession?> {
  @override
  UserSession? build() => null;

  AuthRepository get _auth => ref.read(authRepositoryProvider);

  Future<void> hydrate() async {
    state = await _auth.restore();
  }

  Future<void> login(String email, String password) async {
    final s = await _auth.login(email: email, password: password);
    await _auth.persist(s);
    state = s;
  }

  Future<void> register({
    required String email,
    required String password,
    required String passwordConfirm,
    required String role,
  }) async {
    final s = await _auth.register(
      email: email,
      password: password,
      passwordConfirm: passwordConfirm,
      role: role,
    );
    await _auth.persist(s);
    state = s;
  }

  Future<void> logout() async {
    await _auth.logout();
    state = null;
  }
}
