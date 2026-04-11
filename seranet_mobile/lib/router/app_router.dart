import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../features/applications/applications_screen.dart';
import '../features/auth/login_screen.dart';
import '../features/auth/register_screen.dart';
import '../features/company/company_applicants_screen.dart';
import '../features/company/company_home_screen.dart';
import '../features/company/company_register_screen.dart';
import '../features/company/post_job_screen.dart';
import '../features/feed/feed_screen.dart';
import '../features/jobs/filters_screen.dart';
import '../features/jobs/job_detail_screen.dart';
import '../features/profile/profile_screen.dart';
import '../features/saved/saved_jobs_screen.dart';
import '../features/splash/splash_screen.dart';
import '../providers/session_provider.dart';

final _rootKey = GlobalKey<NavigatorState>(debugLabel: 'root');

final goRouterProvider = Provider<GoRouter>((ref) {
  ref.watch(sessionProvider);
  return GoRouter(
    navigatorKey: _rootKey,
    initialLocation: '/splash',
    routes: [
      GoRoute(path: '/splash', builder: (_, __) => const SplashScreen()),
      GoRoute(path: '/login', builder: (_, __) => const LoginScreen()),
      GoRoute(path: '/register', builder: (_, __) => const RegisterScreen()),
      GoRoute(
        path: '/feed',
        builder: (_, __) => const FeedScreen(),
        routes: [
          GoRoute(
            path: 'job/:id',
            builder: (c, s) => JobDetailScreen(jobId: int.parse(s.pathParameters['id']!)),
          ),
          GoRoute(path: 'filters', builder: (_, __) => const FiltersScreen()),
        ],
      ),
      GoRoute(path: '/applications', builder: (_, __) => const ApplicationsScreen()),
      GoRoute(path: '/saved', builder: (_, __) => const SavedJobsScreen()),
      GoRoute(path: '/profile', builder: (_, __) => const ProfileScreen()),
      GoRoute(path: '/company', builder: (_, __) => const CompanyHomeScreen()),
      GoRoute(path: '/company/register', builder: (_, __) => const CompanyRegisterScreen()),
      GoRoute(path: '/company/post', builder: (_, __) => const PostJobScreen()),
      GoRoute(
        path: '/company/job/:id/applicants',
        builder: (c, s) => CompanyApplicantsScreen(jobId: int.parse(s.pathParameters['id']!)),
      ),
    ],
    redirect: (context, state) {
      final session = ref.read(sessionProvider);
      final loc = state.matchedLocation;
      final guest = session == null;

      if (loc == '/splash') return null;

      if (guest && loc != '/login' && loc != '/register') {
        return '/login';
      }
      if (!guest && session.isSeeker) {
        if (loc == '/login' || loc == '/register') return '/feed';
        if (loc == '/company' || loc.startsWith('/company/')) return '/feed';
      }
      if (!guest && session.isCompany) {
        if (loc == '/login' || loc == '/register') return '/company';
        if (loc == '/feed' || loc.startsWith('/feed/') || loc == '/applications' || loc == '/saved' || loc == '/profile') {
          return '/company';
        }
      }
      return null;
    },
  );
});
