import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/storage/hive_boxes.dart';

final themeModeProvider = NotifierProvider<ThemeModeNotifier, ThemeMode>(ThemeModeNotifier.new);

class ThemeModeNotifier extends Notifier<ThemeMode> {
  @override
  ThemeMode build() {
    final o = HiveBoxes.darkModeOverride;
    if (o == null) return ThemeMode.system;
    return o ? ThemeMode.dark : ThemeMode.light;
  }

  Future<void> setSystem() async {
    await HiveBoxes.setDarkModeOverride(null);
    state = ThemeMode.system;
  }

  Future<void> setLight() async {
    await HiveBoxes.setDarkModeOverride(false);
    state = ThemeMode.light;
  }

  Future<void> setDark() async {
    await HiveBoxes.setDarkModeOverride(true);
    state = ThemeMode.dark;
  }

  Future<void> toggle() async {
    if (state == ThemeMode.dark) {
      await setLight();
    } else {
      await setDark();
    }
  }
}
