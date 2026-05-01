import 'package:flutter/material.dart';

void main() {
  runApp(const HinotoriDemoApp());
}

class HinotoriDemoApp extends StatelessWidget {
  const HinotoriDemoApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      home: Scaffold(
        backgroundColor: const Color(0xFFF7F3EF),
        appBar: AppBar(
          title: const Text('Hinotori Painter Demo'),
        ),
        body: const Center(
          child: Padding(
            padding: EdgeInsets.all(20),
            child: AspectRatio(
              aspectRatio: 3.6,
              child: CustomPaint(
                painter: HinotoriPainter(),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class HinotoriPainter extends CustomPainter {
  const HinotoriPainter();

  static const Color _bodyRed = Color(0xFFAE1D2B);
  static const Color _bodyRedDark = Color(0xFF821521);
  static const Color _bodyRedLight = Color(0xFFD93B4A);
  static const Color _windowBandColor = Color(0xFF27272C);
  static const Color _windowColor = Color(0xFF1B1E23);
  static const Color _windshieldColor = Color(0xFF1A1F25);
  static const Color _underbodyColor = Color(0xFF4A4A50);
  static const Color _outlineColor = Color(0xFF171717);
  static const Color _wheelColor = Color(0xFF3C3C40);
  static const Color _hubColor = Color(0xFF8D8D92);

  @override
  void paint(Canvas canvas, Size size) {
    final double w = size.width;
    final double h = size.height;
    final double stroke = h * 0.012;

    final Paint outlinePaint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = stroke
      ..color = _outlineColor;

    final Path silhouette = Path()
      ..moveTo(w * 0.07, h * 0.69)
      ..quadraticBezierTo(w * 0.04, h * 0.69, w * 0.04, h * 0.64)
      ..lineTo(w * 0.04, h * 0.34)
      ..quadraticBezierTo(w * 0.04, h * 0.25, w * 0.12, h * 0.25)
      ..lineTo(w * 0.74, h * 0.25)
      ..quadraticBezierTo(w * 0.84, h * 0.25, w * 0.90, h * 0.30)
      ..quadraticBezierTo(w * 0.95, h * 0.34, w * 0.98, h * 0.43)
      ..quadraticBezierTo(w * 0.995, h * 0.48, w * 0.98, h * 0.56)
      ..quadraticBezierTo(w * 0.94, h * 0.62, w * 0.89, h * 0.66)
      ..quadraticBezierTo(w * 0.82, h * 0.71, w * 0.74, h * 0.71)
      ..lineTo(w * 0.12, h * 0.71)
      ..quadraticBezierTo(w * 0.04, h * 0.71, w * 0.04, h * 0.66)
      ..close();

    canvas.drawShadow(
      silhouette,
      Colors.black.withOpacity(0.16),
      h * 0.03,
      false,
    );

    canvas.drawPath(
      silhouette,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: const <Color>[
            _bodyRedLight,
            _bodyRed,
            _bodyRedDark,
          ],
          stops: const <double>[0.0, 0.54, 1.0],
        ).createShader(Rect.fromLTWH(0, h * 0.25, w, h * 0.46)),
    );

    canvas.save();
    canvas.clipPath(silhouette);

    final Path windowBand = Path()
      ..moveTo(w * 0.12, h * 0.32)
      ..lineTo(w * 0.76, h * 0.32)
      ..quadraticBezierTo(w * 0.86, h * 0.32, w * 0.92, h * 0.36)
      ..quadraticBezierTo(w * 0.95, h * 0.39, w * 0.96, h * 0.46)
      ..quadraticBezierTo(w * 0.90, h * 0.48, w * 0.82, h * 0.48)
      ..lineTo(w * 0.12, h * 0.48)
      ..close();
    canvas.drawPath(windowBand, Paint()..color = _windowBandColor);

    final Path windshield = Path()
      ..moveTo(w * 0.77, h * 0.31)
      ..quadraticBezierTo(w * 0.91, h * 0.31, w * 0.95, h * 0.39)
      ..quadraticBezierTo(w * 0.97, h * 0.43, w * 0.96, h * 0.50)
      ..quadraticBezierTo(w * 0.90, h * 0.48, w * 0.83, h * 0.46)
      ..quadraticBezierTo(w * 0.78, h * 0.43, w * 0.77, h * 0.36)
      ..close();
    canvas.drawPath(windshield, Paint()..color = _windshieldColor);

    _drawPassengerWindows(canvas, size);

    final Rect doorRect = Rect.fromLTWH(
      w * 0.67,
      h * 0.35,
      w * 0.032,
      h * 0.24,
    );
    _drawDoor(canvas, doorRect, stroke);

    final Path lowerAccent = Path()
      ..moveTo(w * 0.10, h * 0.57)
      ..quadraticBezierTo(w * 0.42, h * 0.53, w * 0.74, h * 0.54)
      ..quadraticBezierTo(w * 0.88, h * 0.54, w * 0.95, h * 0.56)
      ..lineTo(w * 0.95, h * 0.60)
      ..quadraticBezierTo(w * 0.84, h * 0.58, w * 0.72, h * 0.58)
      ..quadraticBezierTo(w * 0.40, h * 0.58, w * 0.09, h * 0.61)
      ..close();
    canvas.drawPath(
      lowerAccent,
      Paint()..color = const Color(0xFFE95F68).withOpacity(0.55),
    );

    final Rect underbodyRect =
        Rect.fromLTWH(w * 0.08, h * 0.62, w * 0.84, h * 0.08);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        underbodyRect,
        Radius.circular(h * 0.02),
      ),
      Paint()..color = _underbodyColor,
    );

    canvas.restore();

    _drawEquipmentBlock(
      canvas,
      Rect.fromLTWH(w * 0.26, h * 0.63, w * 0.12, h * 0.055),
    );
    _drawEquipmentBlock(
      canvas,
      Rect.fromLTWH(w * 0.50, h * 0.63, w * 0.10, h * 0.055),
    );
    _drawBogie(canvas, Offset(w * 0.28, h * 0.73), w, h);
    _drawBogie(canvas, Offset(w * 0.73, h * 0.73), w, h);

    canvas.drawPath(silhouette, outlinePaint);
  }

  void _drawPassengerWindows(Canvas canvas, Size size) {
    final double w = size.width;
    final double h = size.height;
    final List<Rect> windows = <Rect>[
      Rect.fromLTWH(w * 0.18, h * 0.35, w * 0.10, h * 0.10),
      Rect.fromLTWH(w * 0.31, h * 0.35, w * 0.10, h * 0.10),
      Rect.fromLTWH(w * 0.44, h * 0.35, w * 0.10, h * 0.10),
      Rect.fromLTWH(w * 0.57, h * 0.35, w * 0.08, h * 0.10),
    ];

    for (final Rect rect in windows) {
      final RRect glass = RRect.fromRectAndRadius(
        rect,
        Radius.circular(h * 0.012),
      );
      canvas.drawRRect(glass, Paint()..color = _windowColor);
      canvas.drawRRect(
        glass,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = h * 0.006
          ..color = const Color(0xFF3A3A3F),
      );
    }
  }

  void _drawDoor(Canvas canvas, Rect rect, double stroke) {
    final RRect door = RRect.fromRectAndRadius(
      rect,
      Radius.circular(rect.width * 0.42),
    );
    final Paint linePaint = Paint()
      ..color = Colors.white.withOpacity(0.70)
      ..style = PaintingStyle.stroke
      ..strokeWidth = stroke * 0.48;

    canvas.drawRRect(door, linePaint);
    canvas.drawLine(
      Offset(rect.center.dx, rect.top + rect.height * 0.05),
      Offset(rect.center.dx, rect.bottom - rect.height * 0.05),
      linePaint,
    );
  }

  void _drawEquipmentBlock(Canvas canvas, Rect rect) {
    canvas.drawRRect(
      RRect.fromRectAndRadius(rect, Radius.circular(rect.height * 0.18)),
      Paint()..color = const Color(0xFF68686D),
    );
  }

  void _drawBogie(Canvas canvas, Offset center, double w, double h) {
    final RRect base = RRect.fromRectAndRadius(
      Rect.fromCenter(
        center: Offset(center.dx, center.dy - h * 0.032),
        width: w * 0.16,
        height: h * 0.032,
      ),
      Radius.circular(h * 0.012),
    );
    canvas.drawRRect(base, Paint()..color = _underbodyColor);

    for (final double dx in <double>[-w * 0.038, w * 0.038]) {
      final Offset wheelCenter = Offset(center.dx + dx, center.dy);
      canvas.drawCircle(
        wheelCenter,
        h * 0.041,
        Paint()..color = _wheelColor,
      );
      canvas.drawCircle(
        wheelCenter,
        h * 0.017,
        Paint()..color = _hubColor,
      );
    }
  }

  @override
  bool shouldRepaint(covariant HinotoriPainter oldDelegate) {
    return false;
  }
}
