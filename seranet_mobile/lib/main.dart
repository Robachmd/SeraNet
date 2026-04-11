import 'package:flutter/material.dart';
import 'package:flutter_dotenv/flutter_dotenv.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'app.dart';
import 'core/storage/hive_boxes.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await HiveBoxes.init();
  try {
    await dotenv.load(fileName: 'assets/env/.env');
  } catch (_) {
    // Fall back to AppConfig defaults if .env is missing in CI.
  }
  runApp(const ProviderScope(child: SeraNetApp()));
}
