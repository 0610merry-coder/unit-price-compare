import 'package:flutter/material.dart';

import 'screens/home_screen.dart';

void main() {
  runApp(const ToddlerTrainApp());
}

class ToddlerTrainApp extends StatelessWidget {
  const ToddlerTrainApp({super.key});

  @override
  Widget build(BuildContext context) {
    const seedColor = Color(0xFFFF9F43);

    return MaterialApp(
      title: '\u3067\u3093\u3057\u3083\u3067\u3042\u305d\u307c\u3046\uff01',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: false,
        colorScheme: ColorScheme.fromSeed(
          seedColor: seedColor,
          brightness: Brightness.light,
        ),
        scaffoldBackgroundColor: const Color(0xFFFFF7E8),
        elevatedButtonTheme: ElevatedButtonThemeData(
          style: ElevatedButton.styleFrom(
            minimumSize: const Size(0, 72),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(28),
            ),
            textStyle: const TextStyle(
              fontSize: 28,
              fontWeight: FontWeight.bold,
            ),
          ),
        ),
      ),
      home: const HomeScreen(),
    );
  }
}
