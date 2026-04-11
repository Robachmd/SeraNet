import 'package:dio/dio.dart';
import '../config/app_config.dart';
import '../storage/hive_boxes.dart';

/// Attaches Bearer access token, refreshes on 401, retries transient failures.
class JwtInterceptor extends QueuedInterceptor {
  JwtInterceptor(this._dio);

  final Dio _dio;

  @override
  void onRequest(RequestOptions options, RequestInterceptorHandler handler) {
    final t = HiveBoxes.access;
    if (t != null && t.isNotEmpty) {
      options.headers['Authorization'] = 'Bearer $t';
    }
    handler.next(options);
  }

  @override
  Future<void> onError(DioException err, ErrorInterceptorHandler handler) async {
    final req = err.requestOptions;
    final is401 = err.response?.statusCode == 401;
    final alreadyRetried = req.extra['jwt_retried'] == true;

    if (is401 && !alreadyRetried) {
      final newAccess = await _refresh();
      if (newAccess != null) {
        req.headers['Authorization'] = 'Bearer $newAccess';
        req.extra['jwt_retried'] = true;
        try {
          final clone = await _dio.fetch(req);
          return handler.resolve(clone);
        } catch (e) {
          if (e is DioException) return handler.next(e);
        }
      }
      await HiveBoxes.clearAuth();
    }

    // Retry slow / flaky networks once.
    final transient = err.type == DioExceptionType.connectionTimeout ||
        err.type == DioExceptionType.receiveTimeout ||
        err.type == DioExceptionType.connectionError;
    if (transient && req.extra['net_retry'] != true) {
      req.extra['net_retry'] = true;
      await Future<void>.delayed(const Duration(milliseconds: 600));
      try {
        final res = await _dio.fetch(req);
        return handler.resolve(res);
      } catch (e) {
        if (e is DioException) return handler.next(e);
      }
    }

    handler.next(err);
  }

  Future<String?> _refresh() async {
    final refresh = HiveBoxes.refresh;
    if (refresh == null || refresh.isEmpty) return null;
    try {
      final r = await Dio(BaseOptions(baseUrl: '${AppConfig.apiBase}/')).post<Map<String, dynamic>>(
        'auth/token/refresh/',
        data: {'refresh': refresh},
      );
      final access = r.data?['access'] as String?;
      if (access != null) {
        await HiveBoxes.saveTokens(access: access, refresh: refresh);
        return access;
      }
    } catch (_) {}
    return null;
  }
}
