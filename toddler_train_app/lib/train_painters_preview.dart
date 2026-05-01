import 'dart:math' as math;

import 'package:flutter/material.dart';

void main() {
  runApp(const TrainPaintersPreviewApp());
}

class TrainPaintersPreviewApp extends StatelessWidget {
  const TrainPaintersPreviewApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFFB54C47),
          brightness: Brightness.light,
        ),
        scaffoldBackgroundColor: const Color(0xFFF7F4EF),
      ),
      home: const TrainPaintersPreviewScreen(),
    );
  }
}

enum PreviewTrain {
  hayabusa,
  laview,
  hinotori,
  komachi,
  doctorYellow,
  tobuTojo,
}

extension PreviewTrainX on PreviewTrain {
  String get label {
    switch (this) {
      case PreviewTrain.hayabusa:
        return 'Hayabusa';
      case PreviewTrain.laview:
        return 'Laview';
      case PreviewTrain.hinotori:
        return 'Hinotori';
      case PreviewTrain.komachi:
        return 'Komachi';
      case PreviewTrain.doctorYellow:
        return 'Doctor Yellow';
      case PreviewTrain.tobuTojo:
        return 'Tobu Tojo Line';
    }
  }

  CustomPainter get painter {
    switch (this) {
      case PreviewTrain.hayabusa:
        return const HayabusaPainter();
      case PreviewTrain.laview:
        return const LaviewPainter();
      case PreviewTrain.hinotori:
        return const HinotoriPainter();
      case PreviewTrain.komachi:
        return const KomachiPainter();
      case PreviewTrain.doctorYellow:
        return const DoctorYellowPainter();
      case PreviewTrain.tobuTojo:
        return const TobuTojoPainter();
    }
  }
}

class TrainPaintersPreviewScreen extends StatefulWidget {
  const TrainPaintersPreviewScreen({super.key});

  @override
  State<TrainPaintersPreviewScreen> createState() =>
      _TrainPaintersPreviewScreenState();
}

class _TrainPaintersPreviewScreenState
    extends State<TrainPaintersPreviewScreen> {
  PreviewTrain _selectedTrain = PreviewTrain.hayabusa;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Train Painters Preview'),
      ),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            children: [
              Wrap(
                spacing: 10,
                runSpacing: 10,
                children: PreviewTrain.values.map((train) {
                  return ChoiceChip(
                    label: Text(train.label),
                    selected: train == _selectedTrain,
                    onSelected: (_) {
                      setState(() {
                        _selectedTrain = train;
                      });
                    },
                  );
                }).toList(),
              ),
              const SizedBox(height: 16),
              _TrainPreviewCard(
                title: 'Selected: ${_selectedTrain.label}',
                painter: _selectedTrain.painter,
                large: true,
                selected: true,
                onTap: null,
              ),
              const SizedBox(height: 16),
              Expanded(
                child: ListView(
                  children: PreviewTrain.values.map((train) {
                    return Padding(
                      padding: const EdgeInsets.only(bottom: 12),
                      child: _TrainPreviewCard(
                        title: train.label,
                        painter: train.painter,
                        large: false,
                        selected: train == _selectedTrain,
                        onTap: () {
                          setState(() {
                            _selectedTrain = train;
                          });
                        },
                      ),
                    );
                  }).toList(),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _TrainPreviewCard extends StatelessWidget {
  const _TrainPreviewCard({
    required this.title,
    required this.painter,
    required this.large,
    required this.selected,
    required this.onTap,
  });

  final String title;
  final CustomPainter painter;
  final bool large;
  final bool selected;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(24),
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 180),
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(
            color: Colors.white,
            borderRadius: BorderRadius.circular(24),
            border: Border.all(
              color:
                  selected ? const Color(0xFFB54C47) : const Color(0xFFE4DDD2),
              width: selected ? 3 : 1.5,
            ),
            boxShadow: [
              BoxShadow(
                color: Colors.black.withOpacity(0.05),
                blurRadius: 16,
                offset: const Offset(0, 6),
              ),
            ],
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title,
                style: TextStyle(
                  fontSize: large ? 22 : 18,
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 10),
              AspectRatio(
                aspectRatio: 3.6,
                child: CustomPaint(
                  painter: painter,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class HayabusaPainter extends CustomPainter {
  const HayabusaPainter();

  static const Color _bodyTop = Color(0xFFF4F2EE);
  static const Color _bodyBottom = Color(0xFFDAD8D2);
  static const Color _green = Color(0xFF0D9A73);
  static const Color _greenDark = Color(0xFF0C7C5F);
  static const Color _redStripe = Color(0xFFE24C7F);
  static const Color _windowColor = Color(0xFF2A4D69);
  static const Color _windshieldColor = Color(0xFF1C2B35);
  static const Color _underbodyColor = Color(0xFF66676B);
  static const Color _outlineColor = Color(0xFF151515);
  static const Color _wheelColor = Color(0xFF414246);
  static const Color _hubColor = Color(0xFF9A9A9E);

  @override
  void paint(Canvas canvas, Size size) {
    final double w = size.width;
    final double h = size.height;
    final double stroke = h * 0.011;

    final Paint outlinePaint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = stroke
      ..color = _outlineColor;

    final Path silhouette = Path()
      ..moveTo(w * 0.06, h * 0.67)
      ..quadraticBezierTo(w * 0.03, h * 0.67, w * 0.03, h * 0.62)
      ..lineTo(w * 0.03, h * 0.35)
      ..quadraticBezierTo(w * 0.03, h * 0.27, w * 0.11, h * 0.27)
      ..lineTo(w * 0.60, h * 0.27)
      ..quadraticBezierTo(w * 0.73, h * 0.27, w * 0.83, h * 0.29)
      ..quadraticBezierTo(w * 0.92, h * 0.31, w * 0.98, h * 0.38)
      ..quadraticBezierTo(w * 1.00, h * 0.42, w * 0.995, h * 0.47)
      ..quadraticBezierTo(w * 0.99, h * 0.54, w * 0.95, h * 0.60)
      ..quadraticBezierTo(w * 0.89, h * 0.67, w * 0.80, h * 0.71)
      ..quadraticBezierTo(w * 0.76, h * 0.72, w * 0.71, h * 0.72)
      ..lineTo(w * 0.11, h * 0.72)
      ..quadraticBezierTo(w * 0.03, h * 0.72, w * 0.03, h * 0.67)
      ..close();

    canvas.drawShadow(
      silhouette,
      Colors.black.withOpacity(0.16),
      h * 0.028,
      false,
    );

    canvas.drawPath(
      silhouette,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: const <Color>[
            _bodyTop,
            Color(0xFFE8E5E0),
            _bodyBottom,
          ],
        ).createShader(Rect.fromLTWH(0, h * 0.27, w, h * 0.46)),
    );

    canvas.save();
    canvas.clipPath(silhouette);

    final Path greenTop = Path()
      ..moveTo(w * 0.07, h * 0.27)
      ..lineTo(w * 0.62, h * 0.27)
      ..quadraticBezierTo(w * 0.75, h * 0.27, w * 0.84, h * 0.29)
      ..quadraticBezierTo(w * 0.91, h * 0.31, w * 0.97, h * 0.37)
      ..lineTo(w * 0.985, h * 0.43)
      ..quadraticBezierTo(w * 0.93, h * 0.42, w * 0.85, h * 0.41)
      ..lineTo(w * 0.07, h * 0.43)
      ..close();
    canvas.drawPath(
      greenTop,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: const <Color>[
            _green,
            _greenDark,
          ],
        ).createShader(Rect.fromLTWH(w * 0.07, h * 0.27, w * 0.91, h * 0.16)),
    );

    canvas.drawLine(
      Offset(w * 0.08, h * 0.54),
      Offset(w * 0.965, h * 0.54),
      Paint()
        ..color = _redStripe
        ..strokeWidth = math.max(2.0, h * 0.017)
        ..strokeCap = StrokeCap.round,
    );

    final List<Rect> windows = <Rect>[
      Rect.fromLTWH(w * 0.17, h * 0.34, w * 0.025, h * 0.095),
      Rect.fromLTWH(w * 0.22, h * 0.34, w * 0.025, h * 0.095),
      Rect.fromLTWH(w * 0.31, h * 0.34, w * 0.030, h * 0.095),
      Rect.fromLTWH(w * 0.37, h * 0.34, w * 0.030, h * 0.095),
      Rect.fromLTWH(w * 0.43, h * 0.34, w * 0.030, h * 0.095),
      Rect.fromLTWH(w * 0.49, h * 0.34, w * 0.030, h * 0.095),
      Rect.fromLTWH(w * 0.56, h * 0.34, w * 0.028, h * 0.095),
      Rect.fromLTWH(w * 0.62, h * 0.34, w * 0.028, h * 0.095),
    ];
    for (final Rect rect in windows) {
      canvas.drawRRect(
        RRect.fromRectAndRadius(rect, Radius.circular(h * 0.010)),
        Paint()..color = _windowColor,
      );
    }

    final Rect frontDoorRect =
        Rect.fromLTWH(w * 0.67, h * 0.33, w * 0.028, h * 0.24);
    final Rect rearDoorRect =
        Rect.fromLTWH(w * 0.24, h * 0.33, w * 0.030, h * 0.24);
    _drawDoor(canvas, frontDoorRect, stroke, _outlineColor.withOpacity(0.45));
    _drawDoor(canvas, rearDoorRect, stroke, _outlineColor.withOpacity(0.45));

    final Path windshield = Path()
      ..moveTo(w * 0.84, h * 0.31)
      ..quadraticBezierTo(w * 0.92, h * 0.30, w * 0.96, h * 0.35)
      ..quadraticBezierTo(w * 0.975, h * 0.38, w * 0.972, h * 0.43)
      ..quadraticBezierTo(w * 0.93, h * 0.43, w * 0.88, h * 0.42)
      ..quadraticBezierTo(w * 0.85, h * 0.38, w * 0.84, h * 0.31)
      ..close();
    canvas.drawPath(windshield, Paint()..color = _windshieldColor);

    final Rect underbodyRect =
        Rect.fromLTWH(w * 0.08, h * 0.62, w * 0.84, h * 0.07);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        underbodyRect,
        Radius.circular(h * 0.016),
      ),
      Paint()..color = _underbodyColor,
    );

    canvas.restore();

    _drawBogie(
      canvas,
      Offset(w * 0.25, h * 0.73),
      w,
      h,
      baseColor: _underbodyColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );
    _drawBogie(
      canvas,
      Offset(w * 0.69, h * 0.73),
      w,
      h,
      baseColor: _underbodyColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );

    canvas.drawPath(silhouette, outlinePaint);
  }

  @override
  bool shouldRepaint(covariant HayabusaPainter oldDelegate) {
    return false;
  }
}

class MintRedTrainPainter extends HayabusaPainter {
  const MintRedTrainPainter();
}

class LaviewPainter extends CustomPainter {
  const LaviewPainter();

  static const Color _bodyTop = Color(0xFFF2F2F0);
  static const Color _bodyBottom = Color(0xFFDADBD9);
  static const Color _windowColor = Color(0xFFE8C96A);
  static const Color _windowHighlight = Color(0xFFFFF0B2);
  static const Color _windshieldColor = Color(0xFF253038);
  static const Color _skirtColor = Color(0xFF50555A);
  static const Color _roofBoxColor = Color(0xFF979CA1);
  static const Color _outlineColor = Color(0xFF1B1B1B);
  static const Color _wheelColor = Color(0xFF434343);
  static const Color _hubColor = Color(0xFF989898);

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
      ..moveTo(w * 0.08, h * 0.66)
      ..quadraticBezierTo(w * 0.05, h * 0.66, w * 0.05, h * 0.60)
      ..lineTo(w * 0.05, h * 0.34)
      ..quadraticBezierTo(w * 0.05, h * 0.24, w * 0.14, h * 0.24)
      ..lineTo(w * 0.73, h * 0.24)
      ..quadraticBezierTo(w * 0.84, h * 0.24, w * 0.91, h * 0.29)
      ..quadraticBezierTo(w * 0.98, h * 0.35, w * 0.98, h * 0.47)
      ..quadraticBezierTo(w * 0.98, h * 0.61, w * 0.88, h * 0.69)
      ..quadraticBezierTo(w * 0.82, h * 0.72, w * 0.72, h * 0.72)
      ..lineTo(w * 0.14, h * 0.72)
      ..quadraticBezierTo(w * 0.05, h * 0.72, w * 0.05, h * 0.66)
      ..close();

    canvas.drawShadow(
      silhouette,
      Colors.black.withOpacity(0.16),
      h * 0.025,
      false,
    );

    canvas.drawPath(
      silhouette,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: const <Color>[
            _bodyTop,
            Color(0xFFE6E7E4),
            _bodyBottom,
          ],
          stops: const <double>[0.0, 0.58, 1.0],
        ).createShader(Rect.fromLTWH(0, h * 0.24, w, h * 0.48)),
    );

    canvas.save();
    canvas.clipPath(silhouette);

    canvas.drawRect(
      Rect.fromLTWH(0, h * 0.62, w, h * 0.11),
      Paint()..color = _skirtColor,
    );

    final double squareWindowSize = h * 0.17;
    final List<Rect> windows = <Rect>[
      Rect.fromLTWH(w * 0.13, h * 0.30, squareWindowSize, squareWindowSize),
      Rect.fromLTWH(w * 0.28, h * 0.30, squareWindowSize, squareWindowSize),
      Rect.fromLTWH(w * 0.40, h * 0.30, squareWindowSize, squareWindowSize),
      Rect.fromLTWH(w * 0.52, h * 0.30, squareWindowSize, squareWindowSize),
      Rect.fromLTWH(w * 0.64, h * 0.30, squareWindowSize, squareWindowSize),
      Rect.fromLTWH(w * 0.76, h * 0.30, squareWindowSize, squareWindowSize),
    ];

    for (final Rect window in windows) {
      _drawLaviewWindow(canvas, window, h, _windowColor, _windowHighlight);
    }

    final Path windshield = Path()
      ..moveTo(w * 0.84, h * 0.31)
      ..quadraticBezierTo(w * 0.93, h * 0.29, w * 0.975, h * 0.36)
      ..quadraticBezierTo(w * 0.992, h * 0.40, w * 0.988, h * 0.47)
      ..quadraticBezierTo(w * 0.974, h * 0.55, w * 0.91, h * 0.57)
      ..quadraticBezierTo(w * 0.85, h * 0.54, w * 0.83, h * 0.46)
      ..quadraticBezierTo(w * 0.825, h * 0.36, w * 0.84, h * 0.31)
      ..close();
    canvas.drawPath(windshield, Paint()..color = _windshieldColor);

    _drawDoor(canvas, Rect.fromLTWH(w * 0.20, h * 0.31, w * 0.026, h * 0.30),
        stroke, _outlineColor.withOpacity(0.45));
    _drawDoor(canvas, Rect.fromLTWH(w * 0.88, h * 0.31, w * 0.026, h * 0.30),
        stroke, _outlineColor.withOpacity(0.45));

    final RRect roofBox = RRect.fromRectAndRadius(
      Rect.fromLTWH(w * 0.46, h * 0.18, w * 0.09, h * 0.045),
      Radius.circular(h * 0.015),
    );
    canvas.drawRRect(roofBox, Paint()..color = _roofBoxColor);
    canvas.drawRRect(roofBox, outlinePaint);

    canvas.restore();

    _drawBogie(
      canvas,
      Offset(w * 0.24, h * 0.74),
      w,
      h,
      baseColor: _skirtColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );
    _drawBogie(
      canvas,
      Offset(w * 0.67, h * 0.74),
      w,
      h,
      baseColor: _skirtColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );

    canvas.drawPath(silhouette, outlinePaint);
  }

  @override
  bool shouldRepaint(covariant LaviewPainter oldDelegate) {
    return false;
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

    _drawDoor(canvas, Rect.fromLTWH(w * 0.67, h * 0.35, w * 0.032, h * 0.24),
        stroke, Colors.white.withOpacity(0.70));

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

    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(w * 0.26, h * 0.63, w * 0.12, h * 0.055),
        Radius.circular(h * 0.010),
      ),
      Paint()..color = const Color(0xFF68686D),
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(w * 0.50, h * 0.63, w * 0.10, h * 0.055),
        Radius.circular(h * 0.010),
      ),
      Paint()..color = const Color(0xFF68686D),
    );

    _drawBogie(
      canvas,
      Offset(w * 0.28, h * 0.73),
      w,
      h,
      baseColor: _underbodyColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );
    _drawBogie(
      canvas,
      Offset(w * 0.73, h * 0.73),
      w,
      h,
      baseColor: _underbodyColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );

    canvas.drawPath(silhouette, outlinePaint);
  }

  @override
  bool shouldRepaint(covariant HinotoriPainter oldDelegate) {
    return false;
  }
}

class KomachiPainter extends CustomPainter {
  const KomachiPainter();

  static const Color _bodyTop = Color(0xFFF8F7F4);
  static const Color _bodyBottom = Color(0xFFE2E2DE);
  static const Color _roofRed = Color(0xFFE84D56);
  static const Color _noseRed = Color(0xFFD93345);
  static const Color _windowColor = Color(0xFF26292E);
  static const Color _windshieldColor = Color(0xFF1B232B);
  static const Color _oliveStripe = Color(0xFF88907A);
  static const Color _underbodyColor = Color(0xFF585A5E);
  static const Color _outlineColor = Color(0xFF191919);
  static const Color _wheelColor = Color(0xFF3F3F43);
  static const Color _hubColor = Color(0xFF939398);

  @override
  void paint(Canvas canvas, Size size) {
    final double w = size.width;
    final double h = size.height;
    final double stroke = h * 0.011;

    final Paint outlinePaint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = stroke
      ..color = _outlineColor;

    final Path silhouette = Path()
      ..moveTo(w * 0.06, h * 0.66)
      ..quadraticBezierTo(w * 0.03, h * 0.66, w * 0.03, h * 0.61)
      ..lineTo(w * 0.03, h * 0.35)
      ..quadraticBezierTo(w * 0.03, h * 0.26, w * 0.12, h * 0.26)
      ..lineTo(w * 0.66, h * 0.26)
      ..quadraticBezierTo(w * 0.78, h * 0.26, w * 0.86, h * 0.28)
      ..quadraticBezierTo(w * 0.94, h * 0.31, w * 0.985, h * 0.40)
      ..quadraticBezierTo(w * 1.00, h * 0.44, w * 0.992, h * 0.49)
      ..quadraticBezierTo(w * 0.98, h * 0.58, w * 0.92, h * 0.65)
      ..quadraticBezierTo(w * 0.86, h * 0.70, w * 0.77, h * 0.70)
      ..lineTo(w * 0.12, h * 0.70)
      ..quadraticBezierTo(w * 0.03, h * 0.70, w * 0.03, h * 0.66)
      ..close();

    canvas.drawShadow(
      silhouette,
      Colors.black.withOpacity(0.15),
      h * 0.026,
      false,
    );

    canvas.drawPath(
      silhouette,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: const <Color>[
            _bodyTop,
            Color(0xFFF0EFEC),
            _bodyBottom,
          ],
        ).createShader(Rect.fromLTWH(0, h * 0.25, w, h * 0.46)),
    );

    canvas.save();
    canvas.clipPath(silhouette);

    final Path roofAccent = Path()
      ..moveTo(w * 0.08, h * 0.26)
      ..lineTo(w * 0.67, h * 0.26)
      ..quadraticBezierTo(w * 0.79, h * 0.26, w * 0.87, h * 0.28)
      ..lineTo(w * 0.92, h * 0.31)
      ..quadraticBezierTo(w * 0.83, h * 0.30, w * 0.72, h * 0.30)
      ..lineTo(w * 0.08, h * 0.31)
      ..close();
    canvas.drawPath(roofAccent, Paint()..color = _roofRed);

    final Path redNose = Path()
      ..moveTo(w * 0.66, h * 0.30)
      ..quadraticBezierTo(w * 0.84, h * 0.27, w * 0.985, h * 0.40)
      ..quadraticBezierTo(w * 0.98, h * 0.54, w * 0.90, h * 0.61)
      ..quadraticBezierTo(w * 0.82, h * 0.59, w * 0.66, h * 0.49)
      ..close();
    canvas.drawPath(redNose, Paint()..color = _noseRed);

    final Path windshield = Path()
      ..moveTo(w * 0.84, h * 0.33)
      ..quadraticBezierTo(w * 0.91, h * 0.31, w * 0.95, h * 0.37)
      ..quadraticBezierTo(w * 0.965, h * 0.40, w * 0.958, h * 0.45)
      ..quadraticBezierTo(w * 0.92, h * 0.46, w * 0.87, h * 0.45)
      ..quadraticBezierTo(w * 0.845, h * 0.41, w * 0.84, h * 0.33)
      ..close();
    canvas.drawPath(windshield, Paint()..color = _windshieldColor);

    final Rect stripeRect =
        Rect.fromLTWH(w * 0.08, h * 0.55, w * 0.86, h * 0.018);
    canvas.drawRRect(
      RRect.fromRectAndRadius(stripeRect, Radius.circular(h * 0.009)),
      Paint()..color = _oliveStripe,
    );

    final List<Rect> windows = <Rect>[
      Rect.fromLTWH(w * 0.14, h * 0.35, w * 0.09, h * 0.10),
      Rect.fromLTWH(w * 0.26, h * 0.35, w * 0.09, h * 0.10),
      Rect.fromLTWH(w * 0.38, h * 0.35, w * 0.09, h * 0.10),
      Rect.fromLTWH(w * 0.50, h * 0.35, w * 0.09, h * 0.10),
      Rect.fromLTWH(w * 0.62, h * 0.35, w * 0.07, h * 0.10),
    ];
    for (final Rect rect in windows) {
      final RRect glass = RRect.fromRectAndRadius(
        rect,
        Radius.circular(h * 0.012),
      );
      canvas.drawRRect(glass, Paint()..color = _windowColor);
    }

    _drawDoor(canvas, Rect.fromLTWH(w * 0.66, h * 0.34, w * 0.030, h * 0.26),
        stroke, _outlineColor.withOpacity(0.45));

    final Rect underbodyRect =
        Rect.fromLTWH(w * 0.08, h * 0.62, w * 0.84, h * 0.07);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        underbodyRect,
        Radius.circular(h * 0.018),
      ),
      Paint()..color = _underbodyColor,
    );

    canvas.restore();

    _drawBogie(
      canvas,
      Offset(w * 0.24, h * 0.73),
      w,
      h,
      baseColor: _underbodyColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );
    _drawBogie(
      canvas,
      Offset(w * 0.71, h * 0.73),
      w,
      h,
      baseColor: _underbodyColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );

    canvas.drawPath(silhouette, outlinePaint);
  }

  @override
  bool shouldRepaint(covariant KomachiPainter oldDelegate) {
    return false;
  }
}

class DoctorYellowPainter extends CustomPainter {
  const DoctorYellowPainter();

  static const Color _yellowTop = Color(0xFFF9E44F);
  static const Color _yellowBody = Color(0xFFF1D530);
  static const Color _yellowShadow = Color(0xFFD7BA1C);
  static const Color _blueStripe = Color(0xFF2B5FAF);
  static const Color _blueStripeLight = Color(0xFF4879C2);
  static const Color _windowColor = Color(0xFF1F2A35);
  static const Color _windshieldColor = Color(0xFF202831);
  static const Color _underbodyColor = Color(0xFFB6B8BC);
  static const Color _outlineColor = Color(0xFF151515);
  static const Color _wheelColor = Color(0xFF46484C);
  static const Color _hubColor = Color(0xFF9C9EA2);

  @override
  void paint(Canvas canvas, Size size) {
    final double w = size.width;
    final double h = size.height;
    final double stroke = h * 0.011;

    final Paint outlinePaint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = stroke
      ..color = _outlineColor;

    final Path silhouette = Path()
      ..moveTo(w * 0.06, h * 0.67)
      ..quadraticBezierTo(w * 0.03, h * 0.67, w * 0.03, h * 0.62)
      ..lineTo(w * 0.03, h * 0.35)
      ..quadraticBezierTo(w * 0.03, h * 0.27, w * 0.11, h * 0.27)
      ..lineTo(w * 0.68, h * 0.27)
      ..quadraticBezierTo(w * 0.79, h * 0.27, w * 0.87, h * 0.30)
      ..quadraticBezierTo(w * 0.96, h * 0.34, w * 0.99, h * 0.43)
      ..quadraticBezierTo(w * 1.00, h * 0.48, w * 0.99, h * 0.53)
      ..quadraticBezierTo(w * 0.97, h * 0.60, w * 0.89, h * 0.66)
      ..quadraticBezierTo(w * 0.82, h * 0.71, w * 0.74, h * 0.71)
      ..lineTo(w * 0.11, h * 0.71)
      ..quadraticBezierTo(w * 0.03, h * 0.71, w * 0.03, h * 0.67)
      ..close();

    canvas.drawShadow(
      silhouette,
      Colors.black.withOpacity(0.15),
      h * 0.026,
      false,
    );

    canvas.drawPath(
      silhouette,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: const <Color>[
            _yellowTop,
            _yellowBody,
            _yellowShadow,
          ],
        ).createShader(Rect.fromLTWH(0, h * 0.27, w, h * 0.44)),
    );

    canvas.save();
    canvas.clipPath(silhouette);

    canvas.drawLine(
      Offset(w * 0.08, h * 0.48),
      Offset(w * 0.96, h * 0.48),
      Paint()
        ..color = _blueStripe
        ..strokeWidth = math.max(2.4, h * 0.020)
        ..strokeCap = StrokeCap.round,
    );
    canvas.drawLine(
      Offset(w * 0.08, h * 0.56),
      Offset(w * 0.95, h * 0.56),
      Paint()
        ..color = _blueStripeLight
        ..strokeWidth = math.max(1.6, h * 0.012)
        ..strokeCap = StrokeCap.round,
    );

    final List<Rect> windows = <Rect>[
      Rect.fromLTWH(w * 0.17, h * 0.35, w * 0.055, h * 0.085),
      Rect.fromLTWH(w * 0.25, h * 0.35, w * 0.055, h * 0.085),
      Rect.fromLTWH(w * 0.33, h * 0.35, w * 0.055, h * 0.085),
      Rect.fromLTWH(w * 0.41, h * 0.35, w * 0.055, h * 0.085),
      Rect.fromLTWH(w * 0.49, h * 0.35, w * 0.055, h * 0.085),
      Rect.fromLTWH(w * 0.57, h * 0.35, w * 0.055, h * 0.085),
    ];
    for (final Rect rect in windows) {
      canvas.drawRRect(
        RRect.fromRectAndRadius(rect, Radius.circular(h * 0.010)),
        Paint()..color = _windowColor,
      );
    }

    _drawDoor(canvas, Rect.fromLTWH(w * 0.67, h * 0.33, w * 0.030, h * 0.25),
        stroke, _outlineColor.withOpacity(0.45));

    final Path windshield = Path()
      ..moveTo(w * 0.79, h * 0.32)
      ..quadraticBezierTo(w * 0.90, h * 0.30, w * 0.95, h * 0.37)
      ..quadraticBezierTo(w * 0.97, h * 0.40, w * 0.97, h * 0.46)
      ..quadraticBezierTo(w * 0.91, h * 0.45, w * 0.84, h * 0.44)
      ..quadraticBezierTo(w * 0.80, h * 0.40, w * 0.79, h * 0.32)
      ..close();
    canvas.drawPath(windshield, Paint()..color = _windshieldColor);

    final Rect underbodyRect =
        Rect.fromLTWH(w * 0.08, h * 0.62, w * 0.84, h * 0.07);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        underbodyRect,
        Radius.circular(h * 0.016),
      ),
      Paint()..color = _underbodyColor,
    );

    canvas.restore();

    _drawBogie(
      canvas,
      Offset(w * 0.24, h * 0.73),
      w,
      h,
      baseColor: _underbodyColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );
    _drawBogie(
      canvas,
      Offset(w * 0.70, h * 0.73),
      w,
      h,
      baseColor: _underbodyColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );

    canvas.drawPath(silhouette, outlinePaint);
  }

  @override
  bool shouldRepaint(covariant DoctorYellowPainter oldDelegate) {
    return false;
  }
}

class TobuTojoPainter extends CustomPainter {
  const TobuTojoPainter();

  static const Color _bodyTop = Color(0xFFF0F1F3);
  static const Color _bodyBottom = Color(0xFFD5D8DC);
  static const Color _windowColor = Color(0xFF22262B);
  static const Color _cabGlassColor = Color(0xFF1D242C);
  static const Color _orangeColor = Color(0xFFE48D2F);
  static const Color _blueStripe = Color(0xFF2B67B8);
  static const Color _darkStripe = Color(0xFF808891);
  static const Color _underbodyColor = Color(0xFFB8BDC2);
  static const Color _roofBoxColor = Color(0xFF8D949A);
  static const Color _outlineColor = Color(0xFF171717);
  static const Color _wheelColor = Color(0xFF44464A);
  static const Color _hubColor = Color(0xFF989A9E);

  @override
  void paint(Canvas canvas, Size size) {
    final double w = size.width;
    final double h = size.height;
    final double stroke = h * 0.011;

    final Paint outlinePaint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = stroke
      ..color = _outlineColor;

    final Path silhouette = Path()
      ..moveTo(w * 0.05, h * 0.67)
      ..quadraticBezierTo(w * 0.03, h * 0.67, w * 0.03, h * 0.62)
      ..lineTo(w * 0.03, h * 0.30)
      ..quadraticBezierTo(w * 0.03, h * 0.23, w * 0.10, h * 0.23)
      ..lineTo(w * 0.82, h * 0.23)
      ..quadraticBezierTo(w * 0.91, h * 0.23, w * 0.95, h * 0.29)
      ..lineTo(w * 0.97, h * 0.33)
      ..lineTo(w * 0.97, h * 0.60)
      ..quadraticBezierTo(w * 0.96, h * 0.70, w * 0.86, h * 0.70)
      ..lineTo(w * 0.10, h * 0.70)
      ..quadraticBezierTo(w * 0.03, h * 0.70, w * 0.03, h * 0.67)
      ..close();

    canvas.drawShadow(
      silhouette,
      Colors.black.withOpacity(0.14),
      h * 0.020,
      false,
    );

    canvas.drawPath(
      silhouette,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: const <Color>[
            _bodyTop,
            Color(0xFFE4E7EA),
            _bodyBottom,
          ],
        ).createShader(Rect.fromLTWH(0, h * 0.23, w, h * 0.47)),
    );

    canvas.save();
    canvas.clipPath(silhouette);

    canvas.drawLine(
      Offset(w * 0.06, h * 0.48),
      Offset(w * 0.96, h * 0.48),
      Paint()
        ..color = _blueStripe
        ..strokeWidth = math.max(2.0, h * 0.016)
        ..strokeCap = StrokeCap.round,
    );
    canvas.drawLine(
      Offset(w * 0.06, h * 0.54),
      Offset(w * 0.95, h * 0.54),
      Paint()
        ..color = _darkStripe
        ..strokeWidth = math.max(1.4, h * 0.009)
        ..strokeCap = StrokeCap.round,
    );

    final Path cabGlass = Path()
      ..moveTo(w * 0.80, h * 0.29)
      ..lineTo(w * 0.92, h * 0.29)
      ..quadraticBezierTo(w * 0.95, h * 0.30, w * 0.95, h * 0.35)
      ..lineTo(w * 0.95, h * 0.50)
      ..lineTo(w * 0.84, h * 0.50)
      ..quadraticBezierTo(w * 0.80, h * 0.46, w * 0.80, h * 0.39)
      ..close();
    canvas.drawPath(cabGlass, Paint()..color = _cabGlassColor);

    final List<Rect> sideWindows = <Rect>[
      Rect.fromLTWH(w * 0.14, h * 0.33, w * 0.085, h * 0.11),
      Rect.fromLTWH(w * 0.28, h * 0.33, w * 0.085, h * 0.11),
      Rect.fromLTWH(w * 0.42, h * 0.33, w * 0.085, h * 0.11),
      Rect.fromLTWH(w * 0.56, h * 0.33, w * 0.085, h * 0.11),
      Rect.fromLTWH(w * 0.69, h * 0.33, w * 0.060, h * 0.11),
    ];
    for (final Rect rect in sideWindows) {
      canvas.drawRRect(
        RRect.fromRectAndRadius(rect, Radius.circular(h * 0.010)),
        Paint()..color = _windowColor,
      );
    }

    final List<Rect> doors = <Rect>[
      Rect.fromLTWH(w * 0.23, h * 0.30, w * 0.040, h * 0.30),
      Rect.fromLTWH(w * 0.51, h * 0.30, w * 0.040, h * 0.30),
      Rect.fromLTWH(w * 0.75, h * 0.30, w * 0.038, h * 0.30),
    ];
    for (final Rect rect in doors) {
      _drawDoor(canvas, rect, stroke, _outlineColor.withOpacity(0.45));
    }

    final List<Rect> orangePanels = <Rect>[
      Rect.fromLTWH(w * 0.205, h * 0.31, w * 0.010, h * 0.28),
      Rect.fromLTWH(w * 0.275, h * 0.31, w * 0.010, h * 0.28),
      Rect.fromLTWH(w * 0.485, h * 0.31, w * 0.010, h * 0.28),
      Rect.fromLTWH(w * 0.555, h * 0.31, w * 0.010, h * 0.28),
      Rect.fromLTWH(w * 0.735, h * 0.31, w * 0.010, h * 0.28),
      Rect.fromLTWH(w * 0.792, h * 0.31, w * 0.010, h * 0.28),
    ];
    for (final Rect rect in orangePanels) {
      canvas.drawRRect(
        RRect.fromRectAndRadius(rect, Radius.circular(h * 0.008)),
        Paint()..color = _orangeColor,
      );
    }

    final Rect underbodyRect =
        Rect.fromLTWH(w * 0.06, h * 0.62, w * 0.88, h * 0.07);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        underbodyRect,
        Radius.circular(h * 0.012),
      ),
      Paint()..color = _underbodyColor,
    );

    final RRect roofBox = RRect.fromRectAndRadius(
      Rect.fromLTWH(w * 0.44, h * 0.18, w * 0.12, h * 0.040),
      Radius.circular(h * 0.010),
    );
    canvas.drawRRect(roofBox, Paint()..color = _roofBoxColor);

    canvas.restore();

    _drawBogie(
      canvas,
      Offset(w * 0.24, h * 0.73),
      w,
      h,
      baseColor: _underbodyColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );
    _drawBogie(
      canvas,
      Offset(w * 0.68, h * 0.73),
      w,
      h,
      baseColor: _underbodyColor,
      wheelColor: _wheelColor,
      hubColor: _hubColor,
    );

    canvas.drawPath(silhouette, outlinePaint);
  }

  @override
  bool shouldRepaint(covariant TobuTojoPainter oldDelegate) {
    return false;
  }
}

void _drawDoor(Canvas canvas, Rect rect, double stroke, Color color) {
  final RRect door = RRect.fromRectAndRadius(
    rect,
    Radius.circular(rect.width * 0.26),
  );
  final Paint linePaint = Paint()
    ..color = color
    ..style = PaintingStyle.stroke
    ..strokeWidth = stroke * 0.55;

  canvas.drawRRect(door, linePaint);
  canvas.drawLine(
    Offset(rect.center.dx, rect.top + rect.height * 0.06),
    Offset(rect.center.dx, rect.bottom - rect.height * 0.06),
    linePaint,
  );
}

void _drawBogie(
  Canvas canvas,
  Offset center,
  double w,
  double h, {
  required Color baseColor,
  required Color wheelColor,
  required Color hubColor,
}) {
  final RRect base = RRect.fromRectAndRadius(
    Rect.fromCenter(
      center: Offset(center.dx, center.dy - h * 0.030),
      width: w * 0.15,
      height: h * 0.030,
    ),
    Radius.circular(h * 0.012),
  );
  canvas.drawRRect(base, Paint()..color = baseColor);

  for (final double dx in <double>[-w * 0.036, w * 0.036]) {
    final Offset wheelCenter = Offset(center.dx + dx, center.dy);
    canvas.drawCircle(
      wheelCenter,
      h * 0.040,
      Paint()..color = wheelColor,
    );
    canvas.drawCircle(
      wheelCenter,
      h * 0.016,
      Paint()..color = hubColor,
    );
  }
}

void _drawLaviewWindow(
  Canvas canvas,
  Rect rect,
  double h,
  Color windowColor,
  Color highlightColor,
) {
  final RRect glass = RRect.fromRectAndRadius(
    rect,
    Radius.circular(h * 0.018),
  );
  canvas.drawRRect(glass, Paint()..color = windowColor);

  final Rect highlightRect = Rect.fromLTWH(
    rect.left + rect.width * 0.10,
    rect.top + rect.height * 0.10,
    rect.width * 0.18,
    rect.height * 0.74,
  );
  canvas.drawRRect(
    RRect.fromRectAndRadius(
      highlightRect,
      Radius.circular(h * 0.02),
    ),
    Paint()..color = highlightColor.withOpacity(0.70),
  );

  canvas.drawRRect(
    glass,
    Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = h * 0.008
      ..color = const Color(0xFF1B1B1B),
  );
}
