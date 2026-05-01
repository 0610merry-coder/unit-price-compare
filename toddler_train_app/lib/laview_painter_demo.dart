import 'package:flutter/material.dart';

import 'train_painters_preview.dart' show LaviewPainter;

void main() {
  runApp(const LaviewDemoApp());
}

class LaviewDemoApp extends StatelessWidget {
  const LaviewDemoApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      home: Scaffold(
        backgroundColor: const Color(0xFFF7F6F2),
        appBar: AppBar(
          title: const Text('Laview Painter Demo'),
        ),
        body: const Center(
          child: Padding(
            padding: EdgeInsets.all(20),
            child: AspectRatio(
              aspectRatio: 3.6,
              child: CustomPaint(
                painter: LaviewPainter(),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
