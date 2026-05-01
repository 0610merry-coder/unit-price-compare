import 'package:flutter/material.dart';

import 'train_painters_preview.dart' show DoctorYellowPainter;

void main() {
  runApp(const DoctorYellowPainterDemoApp());
}

class DoctorYellowPainterDemoApp extends StatelessWidget {
  const DoctorYellowPainterDemoApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      home: Scaffold(
        backgroundColor: const Color(0xFFF7F4EF),
        appBar: AppBar(
          title: const Text('Doctor Yellow Painter Demo'),
        ),
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: AspectRatio(
              aspectRatio: 3.6,
              child: CustomPaint(
                painter: const DoctorYellowPainter(),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
