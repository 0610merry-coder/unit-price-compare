import 'package:flutter/material.dart';

import 'train_painters_preview.dart' show HayabusaPainter;

void main() {
  runApp(const HayabusaPainterDemoApp());
}

class HayabusaPainterDemoApp extends StatelessWidget {
  const HayabusaPainterDemoApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      home: Scaffold(
        backgroundColor: const Color(0xFFF8F7F2),
        appBar: AppBar(
          title: const Text('Hayabusa Painter Demo'),
        ),
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(20),
            child: AspectRatio(
              aspectRatio: 3.6,
              child: CustomPaint(
                painter: const HayabusaPainter(),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
