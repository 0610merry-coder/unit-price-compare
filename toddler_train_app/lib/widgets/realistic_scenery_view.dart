import 'package:flutter/material.dart';

class RealisticSceneryView extends StatelessWidget {
  const RealisticSceneryView({
    super.key,
    required this.speedKmh,
    required this.distanceToStation,
    required this.sceneryOffset,
  });

  final double speedKmh;
  final double distanceToStation;
  final double sceneryOffset;

  @override
  Widget build(BuildContext context) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(26),
      child: CustomPaint(
        painter: _RealisticSceneryPainter(
          speedKmh: speedKmh,
          distanceToStation: distanceToStation,
          sceneryOffset: sceneryOffset,
        ),
        child: const SizedBox.expand(),
      ),
    );
  }
}

class _RealisticSceneryPainter extends CustomPainter {
  static const double _crossingHideDistance = 210;
  static const double _nearStationSignalDistance = 140;
  static const double _stationStartDistance = 380;

  const _RealisticSceneryPainter({
    required this.speedKmh,
    required this.distanceToStation,
    required this.sceneryOffset,
  });

  final double speedKmh;
  final double distanceToStation;
  final double sceneryOffset;

  @override
  void paint(Canvas canvas, Size size) {
    _drawSky(canvas, size);
    _drawMountains(canvas, size);
    _drawTown(canvas, size);
    _drawAtmosphericHaze(canvas, size);
    _drawLevelCrossingRoad(canvas, size);
    _drawTrack(canvas, size);
    _drawLevelCrossingDetails(canvas, size);
    _drawTracksidePoles(canvas, size);
    _drawSignal(canvas, size);
    _drawStationWhenNear(canvas, size);
    _drawCabFrame(canvas, size);
  }

  void _drawSky(Canvas canvas, Size size) {
    final skyRect = Rect.fromLTWH(0, 0, size.width, size.height * 0.50);
    canvas.drawRect(
      skyRect,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: <Color>[
            Color(0xFF4F79A5),
            Color(0xFF85AAC6),
            Color(0xFFC8CEC8),
            Color(0xFFE4C8A7),
          ],
        ).createShader(skyRect),
    );

    final hazeRect =
        Rect.fromLTWH(0, size.height * 0.26, size.width, size.height * 0.18);
    canvas.drawRect(
      hazeRect,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: <Color>[
            Colors.white.withOpacity(0.04),
            const Color(0xFFECE4D6).withOpacity(0.22),
            Colors.transparent,
          ],
        ).createShader(hazeRect),
    );

    final sunCenter = Offset(size.width * 0.18, size.height * 0.18);
    canvas.drawCircle(
      sunCenter,
      size.shortestSide * 0.055,
      Paint()
        ..shader = RadialGradient(
          colors: <Color>[
            const Color(0xFFFFF4C3).withOpacity(0.92),
            const Color(0xFFFFD67C).withOpacity(0.38),
            const Color(0xFFFFD67C).withOpacity(0.01),
          ],
        ).createShader(
          Rect.fromCircle(center: sunCenter, radius: size.shortestSide * 0.18),
        ),
    );

    final cloudPaint = Paint()..color = Colors.white.withOpacity(0.48);
    _drawCloud(
      canvas,
      Offset(size.width * 0.38, size.height * 0.17),
      22,
      cloudPaint,
    );
    _drawCloud(
      canvas,
      Offset(size.width * 0.72, size.height * 0.23),
      16,
      cloudPaint,
    );
  }

  void _drawCloud(Canvas canvas, Offset center, double radius, Paint paint) {
    final shadowPaint = Paint()
      ..color = const Color(0xFF607287).withOpacity(0.08);
    canvas.drawOval(
      Rect.fromCenter(
        center: center.translate(0, radius * 0.42),
        width: radius * 4.4,
        height: radius * 1.2,
      ),
      shadowPaint,
    );
    canvas.drawOval(
      Rect.fromCenter(
        center: center.translate(-radius * 0.95, radius * 0.10),
        width: radius * 1.8,
        height: radius * 1.15,
      ),
      paint,
    );
    canvas.drawOval(
      Rect.fromCenter(
        center: center,
        width: radius * 2.1,
        height: radius * 1.4,
      ),
      paint,
    );
    canvas.drawOval(
      Rect.fromCenter(
        center: center.translate(radius * 1.05, radius * 0.08),
        width: radius * 1.7,
        height: radius * 1.08,
      ),
      paint,
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromCenter(
          center: center.translate(radius * 0.05, radius * 0.42),
          width: radius * 3.5,
          height: radius * 0.85,
        ),
        Radius.circular(radius),
      ),
      paint,
    );
  }

  void _drawMountains(Canvas canvas, Size size) {
    for (final layer in <({
      List<Color> colors,
      double y,
      double peak,
      double base,
    })>[
      (
        colors: <Color>[
          const Color(0xFF8AA0AF),
          const Color(0xFF7A8D99),
          const Color(0xFF6B7E8D),
        ],
        y: 0.40,
        peak: 0.23,
        base: 0.58,
      ),
      (
        colors: <Color>[
          const Color(0xFF6B7E87),
          const Color(0xFF55666E),
          const Color(0xFF43525B),
        ],
        y: 0.47,
        peak: 0.31,
        base: 0.60,
      ),
    ]) {
      final path = Path()
        ..moveTo(0, size.height * layer.y)
        ..quadraticBezierTo(
          size.width * 0.18,
          size.height * layer.peak,
          size.width * 0.36,
          size.height * layer.y,
        )
        ..quadraticBezierTo(
          size.width * 0.54,
          size.height * (layer.peak + 0.05),
          size.width * 0.72,
          size.height * layer.y,
        )
        ..quadraticBezierTo(
          size.width * 0.86,
          size.height * (layer.peak - 0.02),
          size.width,
          size.height * layer.y,
        )
        ..lineTo(size.width, size.height * layer.base)
        ..lineTo(0, size.height * layer.base)
        ..close();
      canvas.drawPath(
        path,
        Paint()
          ..shader = LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: layer.colors,
          ).createShader(
            Rect.fromLTWH(0, size.height * layer.peak, size.width,
                size.height * (layer.base - layer.peak)),
          ),
      );
    }
  }

  void _drawTown(Canvas canvas, Size size) {
    final zone = ((sceneryOffset / 520).floor()) % 4;
    final groundRect =
        Rect.fromLTWH(0, size.height * 0.46, size.width, size.height * 0.54);
    canvas.drawRect(
      groundRect,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: <Color>[
            zone == 1 ? const Color(0xFF94A85F) : const Color(0xFF6E8558),
            zone == 2 ? const Color(0xFF5A7074) : const Color(0xFF4F6648),
            zone == 3 ? const Color(0xFF445055) : const Color(0xFF364734),
          ],
        ).createShader(groundRect),
    );

    switch (zone) {
      case 0:
        _drawSuburbanHouses(canvas, size);
      case 1:
        _drawRiceFields(canvas, size);
      case 2:
        _drawRiverSide(canvas, size);
      case 3:
        _drawCityBlocks(canvas, size);
    }
  }

  void _drawAtmosphericHaze(Canvas canvas, Size size) {
    final hazeRect =
        Rect.fromLTWH(0, size.height * 0.34, size.width, size.height * 0.22);
    canvas.drawRect(
      hazeRect,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: <Color>[
            const Color(0xFFEDE4D6).withOpacity(0.20),
            const Color(0xFFE3DBCE).withOpacity(0.10),
            Colors.transparent,
          ],
        ).createShader(hazeRect),
    );
  }

  void _drawSuburbanHouses(Canvas canvas, Size size) {
    final scroll = (sceneryOffset * 0.48) % 92;
    const wallColors = <Color>[
      Color(0xFFD8D0C2),
      Color(0xFFC9CFC7),
      Color(0xFFD5C5B4),
    ];
    const roofColors = <Color>[
      Color(0xFF7A4E40),
      Color(0xFF5D5E66),
      Color(0xFF815A4B),
    ];

    for (double x = -100 - scroll; x < size.width + 120; x += 92) {
      final houseWidth = size.width * 0.13;
      final houseHeight = size.height * 0.075;
      final top = size.height * (0.43 + ((x.abs() / 80).floor() % 2) * 0.025);
      final colorIndex = ((x.abs() / 92).floor()) % wallColors.length;
      final bodyRect = Rect.fromLTWH(x, top, houseWidth, houseHeight);
      final roof = Path()
        ..moveTo(x - houseWidth * 0.08, top)
        ..lineTo(x + houseWidth * 0.50, top - houseHeight * 0.52)
        ..lineTo(x + houseWidth * 1.08, top)
        ..close();

      canvas.drawRRect(
        RRect.fromRectAndRadius(
          bodyRect.shift(const Offset(3, 4)),
          const Radius.circular(5),
        ),
        Paint()..color = Colors.black.withOpacity(0.12),
      );
      canvas.drawPath(
        roof.shift(const Offset(0, 2)),
        Paint()..color = Colors.black.withOpacity(0.12),
      );
      canvas.drawPath(roof, Paint()..color = roofColors[colorIndex]);
      canvas.drawRRect(
        RRect.fromRectAndRadius(bodyRect, const Radius.circular(5)),
        Paint()..color = wallColors[colorIndex],
      );
      canvas.drawRect(
        Rect.fromLTWH(x, top + houseHeight * 0.10, houseWidth, houseHeight * 0.10),
        Paint()..color = Colors.white.withOpacity(0.16),
      );
      canvas.drawRect(
        Rect.fromLTWH(
          x + houseWidth * 0.16,
          top + houseHeight * 0.25,
          houseWidth * 0.20,
          houseHeight * 0.24,
        ),
        Paint()..color = const Color(0xFFA9C0CD),
      );
      canvas.drawRect(
        Rect.fromLTWH(
          x + houseWidth * 0.56,
          top + houseHeight * 0.34,
          houseWidth * 0.22,
          houseHeight * 0.48,
        ),
        Paint()..color = const Color(0xFF6B5A4C),
      );
      canvas.drawRect(
        Rect.fromLTWH(
          x - houseWidth * 0.06,
          top + houseHeight * 0.84,
          houseWidth * 1.12,
          houseHeight * 0.08,
        ),
        Paint()..color = const Color(0xFF5E684D).withOpacity(0.55),
      );
    }

    _drawTrees(canvas, size, baseY: size.height * 0.55, spacing: 64);
  }

  void _drawRiceFields(Canvas canvas, Size size) {
    final fieldPaint = Paint()..color = const Color(0xFF9DBB5C);
    final waterPaint = Paint()
      ..color = const Color(0xFF96B9BA).withOpacity(0.40);
    final ridgePaint = Paint()
      ..color = const Color(0xFF678344)
      ..strokeWidth = 1.4;
    final glossPaint = Paint()
      ..color = Colors.white.withOpacity(0.18)
      ..strokeWidth = 1.0;

    for (int i = 0; i < 5; i++) {
      final y = size.height * (0.50 + i * 0.075);
      final bandHeight = size.height * (0.038 + i * 0.002);
      canvas.drawRect(
        Rect.fromLTWH(0, y, size.width, bandHeight),
        i.isEven ? fieldPaint : waterPaint,
      );
      canvas.drawLine(
        Offset(0, y),
        Offset(size.width, y + 10),
        ridgePaint,
      );
      if (i.isOdd) {
        canvas.drawLine(
          Offset(size.width * 0.18, y + bandHeight * 0.28),
          Offset(size.width * 0.88, y + bandHeight * 0.12),
          glossPaint,
        );
      }
    }

    _drawTrees(canvas, size, baseY: size.height * 0.48, spacing: 90);
  }

  void _drawRiverSide(Canvas canvas, Size size) {
    final bankPaint = Paint()
      ..color = const Color(0xFF6B8361).withOpacity(0.80);
    canvas.drawPath(
      Path()
        ..moveTo(0, size.height * 0.50)
        ..cubicTo(
          size.width * 0.24,
          size.height * 0.47,
          size.width * 0.46,
          size.height * 0.61,
          size.width,
          size.height * 0.53,
        )
        ..lineTo(size.width, size.height * 0.61)
        ..cubicTo(
          size.width * 0.46,
          size.height * 0.67,
          size.width * 0.22,
          size.height * 0.56,
          0,
          size.height * 0.60,
        )
        ..close(),
      bankPaint,
    );

    final river = Path()
      ..moveTo(0, size.height * 0.53)
      ..cubicTo(
        size.width * 0.22,
        size.height * 0.49,
        size.width * 0.52,
        size.height * 0.66,
        size.width,
        size.height * 0.57,
      )
      ..lineTo(size.width, size.height * 0.74)
      ..cubicTo(
        size.width * 0.58,
        size.height * 0.80,
        size.width * 0.26,
        size.height * 0.62,
        0,
        size.height * 0.69,
      )
      ..close();

    canvas.drawPath(
      river,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: <Color>[
            const Color(0xFF82B6C7).withOpacity(0.90),
            const Color(0xFF5C8898).withOpacity(0.94),
            const Color(0xFF486A78).withOpacity(0.96),
          ],
        ).createShader(Rect.fromLTWH(
            0, size.height * 0.50, size.width, size.height * 0.25)),
    );

    final reflectionPaint = Paint()
      ..color = Colors.white.withOpacity(0.16)
      ..strokeWidth = 2.0
      ..strokeCap = StrokeCap.round;
    canvas.drawLine(
      Offset(size.width * 0.18, size.height * 0.60),
      Offset(size.width * 0.42, size.height * 0.66),
      reflectionPaint,
    );
    canvas.drawLine(
      Offset(size.width * 0.60, size.height * 0.65),
      Offset(size.width * 0.82, size.height * 0.60),
      reflectionPaint,
    );

    final bridgePaint = Paint()
      ..color = const Color(0xFFCED4D8).withOpacity(0.72)
      ..strokeWidth = 4;
    canvas.drawLine(
      Offset(size.width * 0.03, size.height * 0.55),
      Offset(size.width * 0.36, size.height * 0.63),
      bridgePaint,
    );
    canvas.drawLine(
      Offset(size.width * 0.64, size.height * 0.60),
      Offset(size.width * 0.98, size.height * 0.52),
      bridgePaint,
    );
  }

  void _drawCityBlocks(Canvas canvas, Size size) {
    final scroll = (sceneryOffset * 0.38) % 74;

    for (double x = -90 - scroll; x < size.width + 120; x += 74) {
      final buildingHeight =
          size.height * (0.09 + ((x.abs() / 50).floor() % 5) * 0.020);
      final width = size.width * 0.12;
      final top = size.height * 0.47 - buildingHeight;
      final buildingRect = Rect.fromLTWH(x, top, width, buildingHeight);

      canvas.drawRRect(
        RRect.fromRectAndRadius(
          buildingRect.shift(const Offset(3, 4)),
          const Radius.circular(3),
        ),
        Paint()..color = Colors.black.withOpacity(0.16),
      );
      canvas.drawRRect(
        RRect.fromRectAndRadius(buildingRect, const Radius.circular(3)),
        Paint()
          ..shader = LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: <Color>[
              const Color(0xFFA7B0B4),
              const Color(0xFF858E93),
              const Color(0xFF6C7479),
            ],
          ).createShader(buildingRect),
      );
      canvas.drawRect(
        Rect.fromLTWH(x, top - 4, width, 4),
        Paint()..color = const Color(0xFF6C7479),
      );

      for (double wx = x + 7; wx < x + width - 8; wx += 12) {
        for (double wy = top + 10; wy < top + buildingHeight - 8; wy += 14) {
          canvas.drawRect(
            Rect.fromLTWH(wx, wy, 5, 7),
            Paint()
              ..color = (((wx + wy) / 7).floor().isEven
                      ? const Color(0xFFEAF3F7)
                      : const Color(0xFFBFD2DC))
                  .withOpacity(0.72),
          );
        }
      }
    }
  }

  void _drawTrees(
    Canvas canvas,
    Size size, {
    required double baseY,
    required double spacing,
  }) {
    final scroll = (sceneryOffset * 0.55) % spacing;
    final trunkPaint = Paint()..color = const Color(0xFF684A35);
    final leafPaint = Paint()..color = const Color(0xFF356A43);
    final leafShadowPaint = Paint()..color = const Color(0xFF23492E);

    for (double x = -60 - scroll; x < size.width + 80; x += spacing) {
      final radius =
          size.shortestSide * (0.026 + ((x.abs() / 60).floor() % 2) * 0.007);
      canvas.drawRect(
        Rect.fromLTWH(x - radius * 0.18, baseY - radius * 0.15, radius * 0.36,
            radius * 1.18),
        trunkPaint,
      );
      canvas.drawOval(
        Rect.fromCenter(
          center: Offset(x, baseY - radius * 0.52),
          width: radius * 1.95,
          height: radius * 1.55,
        ),
        leafShadowPaint,
      );
      canvas.drawOval(
        Rect.fromCenter(
          center: Offset(x - radius * 0.52, baseY - radius * 0.34),
          width: radius * 1.22,
          height: radius * 1.02,
        ),
        leafPaint,
      );
      canvas.drawOval(
        Rect.fromCenter(
          center: Offset(x + radius * 0.54, baseY - radius * 0.36),
          width: radius * 1.18,
          height: radius * 0.96,
        ),
        leafPaint,
      );
      canvas.drawOval(
        Rect.fromCenter(
          center: Offset(x, baseY - radius * 0.64),
          width: radius * 1.48,
          height: radius * 1.10,
        ),
        Paint()..color = const Color(0xFF4D8A5D),
      );
    }
  }

  void _drawLevelCrossingRoad(Canvas canvas, Size size) {
    final progress = _crossingProgress;
    if (distanceToStation < _crossingHideDistance ||
        progress < 0.08 ||
        progress > 0.94) {
      return;
    }

    final depth = progress * progress;
    final y = _lerp(size.height * 0.35, size.height * 1.02, depth);
    final bandHeight = _lerp(size.height * 0.018, size.height * 0.20, depth);
    final slope = _lerp(size.height * 0.006, size.height * 0.052, depth);

    final road = Path()
      ..moveTo(0, y - bandHeight * 0.50 - slope)
      ..lineTo(size.width, y - bandHeight * 0.50 + slope)
      ..lineTo(size.width, y + bandHeight * 0.50 + slope)
      ..lineTo(0, y + bandHeight * 0.50 - slope)
      ..close();

    canvas.drawPath(road, Paint()..color = const Color(0xFF3B3F42));
    canvas.drawLine(
      Offset(0, y - bandHeight * 0.34 - slope),
      Offset(size.width, y - bandHeight * 0.34 + slope),
      Paint()
        ..color = Colors.white.withOpacity(0.55)
        ..strokeWidth = _lerp(1.0, 4.0, depth),
    );
    canvas.drawLine(
      Offset(0, y + bandHeight * 0.34 - slope),
      Offset(size.width, y + bandHeight * 0.34 + slope),
      Paint()
        ..color = Colors.white.withOpacity(0.40)
        ..strokeWidth = _lerp(1.0, 4.0, depth),
    );
  }

  void _drawLevelCrossingDetails(Canvas canvas, Size size) {
    final progress = _crossingProgress;
    if (distanceToStation < _crossingHideDistance ||
        progress < 0.08 ||
        progress > 0.94) {
      return;
    }

    final depth = progress * progress;
    final y = _lerp(size.height * 0.35, size.height * 1.02, depth);
    final sideOffset = _lerp(size.width * 0.16, size.width * 0.54, depth);
    final postHeight = _lerp(size.height * 0.055, size.height * 0.22, depth);
    final postWidth = _lerp(2.0, 8.0, depth);
    final center = size.width * 0.50;

    for (final side in <double>[-1, 1]) {
      final x = center + side * sideOffset;
      final postTop = y - postHeight;
      final postPaint = Paint()
        ..color = const Color(0xFF25282A)
        ..strokeWidth = postWidth
        ..strokeCap = StrokeCap.round;
      final barrierPaint = Paint()
        ..color = const Color(0xFFE23A3A)
        ..strokeWidth = _lerp(2.0, 9.0, depth)
        ..strokeCap = StrokeCap.round;
      final barrierBasePaint = Paint()
        ..color = const Color(0xFFFFF4E0)
        ..strokeWidth = _lerp(4.0, 14.0, depth)
        ..strokeCap = StrokeCap.round;

      canvas.drawLine(Offset(x, y), Offset(x, postTop), postPaint);
      canvas.drawCircle(
        Offset(x, postTop - postHeight * 0.18),
        _lerp(3.0, 13.0, depth),
        Paint()..color = const Color(0xFFE5452F),
      );

      final armStart = Offset(x, postTop + postHeight * 0.22);
      final armEnd =
          Offset(x - side * sideOffset * 0.72, postTop + postHeight * 0.42);
      canvas.drawLine(armStart, armEnd, barrierBasePaint);
      canvas.drawLine(armStart, armEnd, barrierPaint);

      _drawCrossbuck(
        canvas,
        center: Offset(x, postTop - postHeight * 0.48),
        sizeValue: _lerp(6.0, 26.0, depth),
      );
    }
  }

  double get _crossingProgress {
    final cycle = (sceneryOffset % 760) / 760;
    return cycle;
  }

  void _drawCrossbuck(
    Canvas canvas, {
    required Offset center,
    required double sizeValue,
  }) {
    final shadowPaint = Paint()
      ..color = const Color(0xFF222426)
      ..strokeWidth = sizeValue * 0.26
      ..strokeCap = StrokeCap.round;
    final whitePaint = Paint()
      ..color = Colors.white
      ..strokeWidth = sizeValue * 0.18
      ..strokeCap = StrokeCap.round;
    final redPaint = Paint()
      ..color = const Color(0xFFE23A3A)
      ..strokeWidth = sizeValue * 0.07
      ..strokeCap = StrokeCap.round;

    final a = Offset(sizeValue * 0.50, sizeValue * 0.32);
    final b = Offset(sizeValue * 0.50, -sizeValue * 0.32);

    canvas.drawLine(center - a, center + a, shadowPaint);
    canvas.drawLine(center - b, center + b, shadowPaint);
    canvas.drawLine(center - a, center + a, whitePaint);
    canvas.drawLine(center - b, center + b, whitePaint);
    canvas.drawLine(center - a * 0.72, center + a * 0.72, redPaint);
    canvas.drawLine(center - b * 0.72, center + b * 0.72, redPaint);
  }

  void _drawTrack(Canvas canvas, Size size) {
    final vanishingPoint = Offset(size.width * 0.50, size.height * 0.29);
    final leftBottom = Offset(size.width * 0.02, size.height);
    final rightBottom = Offset(size.width * 0.98, size.height);

    final ballast = Path()
      ..moveTo(vanishingPoint.dx - size.width * 0.035, vanishingPoint.dy)
      ..lineTo(vanishingPoint.dx + size.width * 0.035, vanishingPoint.dy)
      ..lineTo(rightBottom.dx, rightBottom.dy)
      ..lineTo(leftBottom.dx, leftBottom.dy)
      ..close();

    canvas.drawPath(
      ballast,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: <Color>[
            Color(0xFF878A8A),
            Color(0xFF5A5C5D),
            Color(0xFF343537),
          ],
        ).createShader(Rect.fromLTWH(
            0, size.height * 0.29, size.width, size.height * 0.71)),
    );

    final gravelPaint = Paint()
      ..strokeCap = StrokeCap.round
      ..strokeWidth = 1.2;
    for (int i = 0; i < 24; i++) {
      final t = i / 23;
      final eased = t * t;
      final y = _lerp(size.height * 0.98, vanishingPoint.dy + 8, eased);
      final halfWidth = _lerp(size.width * 0.46, size.width * 0.04, eased);
      gravelPaint.color = (i.isEven
              ? const Color(0xFF9B9A95)
              : const Color(0xFF6D6B68))
          .withOpacity(0.16);
      canvas.drawLine(
        Offset(size.width * 0.50 - halfWidth, y),
        Offset(size.width * 0.50 + halfWidth, y + 2),
        gravelPaint,
      );
    }

    _drawSleepers(canvas, size, vanishingPoint);

    final railPaint = Paint()
      ..color = const Color(0xFFE3E6E7)
      ..strokeWidth = size.shortestSide * 0.010
      ..strokeCap = StrokeCap.round;
    final railShadowPaint = Paint()
      ..color = Colors.black.withOpacity(0.35)
      ..strokeWidth = size.shortestSide * 0.016
      ..strokeCap = StrokeCap.round;

    final leftRailBottom = Offset(size.width * 0.25, size.height);
    final rightRailBottom = Offset(size.width * 0.75, size.height);
    final leftRailTop =
        Offset(vanishingPoint.dx - size.width * 0.020, vanishingPoint.dy);
    final rightRailTop =
        Offset(vanishingPoint.dx + size.width * 0.020, vanishingPoint.dy);

    canvas.drawLine(leftRailBottom.translate(2, 3), leftRailTop.translate(1, 1),
        railShadowPaint);
    canvas.drawLine(rightRailBottom.translate(-2, 3),
        rightRailTop.translate(-1, 1), railShadowPaint);
    canvas.drawLine(leftRailBottom, leftRailTop, railPaint);
    canvas.drawLine(rightRailBottom, rightRailTop, railPaint);
    canvas.drawLine(
      leftRailBottom.translate(0, -2),
      leftRailTop,
      Paint()
        ..color = Colors.white.withOpacity(0.20)
        ..strokeWidth = size.shortestSide * 0.004
        ..strokeCap = StrokeCap.round,
    );
    canvas.drawLine(
      rightRailBottom.translate(0, -2),
      rightRailTop,
      Paint()
        ..color = Colors.white.withOpacity(0.20)
        ..strokeWidth = size.shortestSide * 0.004
        ..strokeCap = StrokeCap.round,
    );

    final centerLinePaint = Paint()
      ..color = Colors.white.withOpacity(0.14)
      ..strokeWidth = 1.4;
    canvas.drawLine(Offset(size.width * 0.50, size.height), vanishingPoint,
        centerLinePaint);
  }

  void _drawSleepers(Canvas canvas, Size size, Offset vanishingPoint) {
    final sleeperPaint = Paint()
      ..color = const Color(0xFF7C573E)
      ..strokeWidth = size.shortestSide * 0.014
      ..strokeCap = StrokeCap.round;
    final phase = (sceneryOffset % 18) / 18;

    for (int i = 0; i < 18; i++) {
      final rawT = _wrap01((i / 18) + phase);
      final t = rawT * rawT;
      final y = _lerp(vanishingPoint.dy + 4, size.height * 0.98, t);
      final halfWidth = _lerp(size.width * 0.020, size.width * 0.42, t);
      final centerX = vanishingPoint.dx;
      canvas.drawLine(
        Offset(centerX - halfWidth, y),
        Offset(centerX + halfWidth, y),
        sleeperPaint,
      );
    }
  }

  void _drawTracksidePoles(Canvas canvas, Size size) {
    final polePaint = Paint()
      ..color = const Color(0xFF555B60)
      ..strokeWidth = 3.0
      ..strokeCap = StrokeCap.round;
    final wirePaint = Paint()
      ..color = const Color(0xFF343A40).withOpacity(0.75)
      ..strokeWidth = 1.5;

    final phase = (sceneryOffset % 120) / 120;
    for (int i = 0; i < 9; i++) {
      final depth = _wrap01((i / 9) + phase);
      final t = depth * depth;
      final y = _lerp(size.height * 0.34, size.height * 0.96, t);
      final sideOffset = _lerp(size.width * 0.04, size.width * 0.47, t);
      final poleHeight = _lerp(size.height * 0.045, size.height * 0.28, t);

      for (final side in <double>[-1, 1]) {
        final x = size.width * 0.50 + side * sideOffset;
        final armEndX = x - side * poleHeight * 0.42;
        final armY = y - poleHeight * 0.78;

        canvas.drawLine(Offset(x, y), Offset(x, y - poleHeight), polePaint);
        canvas.drawLine(
          Offset(x, armY),
          Offset(armEndX, armY),
          polePaint,
        );
        canvas.drawLine(
          Offset(armEndX, armY),
          Offset(size.width * 0.50, size.height * 0.31),
          wirePaint,
        );
      }
    }

    canvas.drawLine(
      Offset(0, size.height * 0.17),
      Offset(size.width, size.height * 0.25),
      wirePaint,
    );
    canvas.drawLine(
      Offset(0, size.height * 0.24),
      Offset(size.width, size.height * 0.32),
      wirePaint,
    );
  }

  void _drawSignal(Canvas canvas, Size size) {
    final nearStation = distanceToStation < _nearStationSignalDistance;
    final tooFastNearStation = nearStation && speedKmh > 45;
    final signalColor = tooFastNearStation
        ? const Color(0xFFE53E3E)
        : nearStation
            ? const Color(0xFFF2C94C)
            : const Color(0xFF31B66A);

    final signalBase = Offset(size.width * 0.76, size.height * 0.43);
    final polePaint = Paint()
      ..color = const Color(0xFF303336)
      ..strokeWidth = 4
      ..strokeCap = StrokeCap.round;

    canvas.drawLine(
        signalBase, signalBase.translate(0, size.height * 0.22), polePaint);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromCenter(
          center: signalBase.translate(0, -size.height * 0.025),
          width: size.width * 0.10,
          height: size.height * 0.14,
        ),
        const Radius.circular(10),
      ),
      Paint()..color = Colors.black.withOpacity(0.16),
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromCenter(
          center: signalBase.translate(0, -size.height * 0.025),
          width: size.width * 0.08,
          height: size.height * 0.12,
        ),
        const Radius.circular(8),
      ),
      Paint()..color = const Color(0xFF1C1E20),
    );
    final hoodPath = Path()
      ..moveTo(signalBase.dx - size.width * 0.028, signalBase.dy - size.height * 0.046)
      ..lineTo(signalBase.dx + size.width * 0.028, signalBase.dy - size.height * 0.046)
      ..lineTo(signalBase.dx + size.width * 0.036, signalBase.dy - size.height * 0.020)
      ..lineTo(signalBase.dx - size.width * 0.036, signalBase.dy - size.height * 0.020)
      ..close();
    canvas.drawPath(hoodPath, Paint()..color = const Color(0xFF24282B));
    canvas.drawCircle(
      signalBase.translate(0, -size.height * 0.025),
      size.shortestSide * 0.026,
      Paint()..color = signalColor,
    );
    canvas.drawCircle(
      signalBase.translate(0, -size.height * 0.025),
      size.shortestSide * 0.040,
      Paint()..color = signalColor.withOpacity(0.18),
    );
  }

  void _drawStationWhenNear(Canvas canvas, Size size) {
    if (distanceToStation > _stationStartDistance) {
      return;
    }

    final approach =
        (1.0 - (distanceToStation.clamp(0.0, _stationStartDistance) /
                _stationStartDistance))
            .toDouble();
    final closeness = _easeOut(approach);
    final platformReveal = _easeOut(_interval(approach, 0.0, 0.72));
    final platformDepth = _easeInOut(_interval(approach, 0.10, 1.0));
    final platformSpread = _easeInOut(_interval(approach, 0.16, 0.92));
    final wallReveal = _easeInOut(_interval(approach, 0.34, 0.96));
    final signReveal = _easeOut(_interval(approach, 0.08, 0.78));
    final pillarReveal = _easeInOut(_interval(approach, 0.22, 0.88));
    final benchReveal = _easeOut(_interval(approach, 0.62, 1.0));
    final vp = Offset(size.width * 0.50, size.height * 0.30);
    final platformTopY =
        _lerp(size.height * 0.47, size.height * 0.34, closeness);
    final platformBottomY = _lerp(
      platformTopY + size.height * 0.11,
      size.height * 1.04,
      platformDepth,
    );
    final outerTopY = platformTopY + size.height * (0.03 + 0.09 * platformSpread);
    final leftOuterTopX = _lerp(size.width * 0.31, 0, platformSpread);
    final rightOuterTopX = _lerp(size.width * 0.69, size.width, platformSpread);
    final leftOuterBottomX = _lerp(size.width * 0.20, 0, platformSpread);
    final rightOuterBottomX =
        _lerp(size.width * 0.80, size.width, platformSpread);
    final innerTopGap =
        _lerp(size.width * 0.036, size.width * 0.080, closeness);
    final innerBottomGap =
        _lerp(size.width * 0.11, size.width * 0.26, platformDepth);

    final leftPlatform = Path()
      ..moveTo(leftOuterBottomX, platformBottomY)
      ..lineTo(size.width * 0.50 - innerBottomGap, platformBottomY)
      ..lineTo(vp.dx - innerTopGap, platformTopY)
      ..lineTo(leftOuterTopX, outerTopY)
      ..close();
    final rightPlatform = Path()
      ..moveTo(rightOuterBottomX, platformBottomY)
      ..lineTo(size.width * 0.50 + innerBottomGap, platformBottomY)
      ..lineTo(vp.dx + innerTopGap, platformTopY)
      ..lineTo(rightOuterTopX, outerTopY)
      ..close();

    final platformPaint = Paint()
      ..shader = LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: <Color>[
          const Color(0xFFD8D8D2).withOpacity(0.36 + platformReveal * 0.64),
          const Color(0xFFB9BBB5).withOpacity(0.42 + platformReveal * 0.58),
          const Color(0xFF8F9698).withOpacity(0.48 + platformReveal * 0.50),
        ],
      ).createShader(Rect.fromLTWH(
        0,
        platformTopY,
        size.width,
        platformBottomY - platformTopY,
      ));
    canvas.drawPath(leftPlatform, platformPaint);
    canvas.drawPath(rightPlatform, platformPaint);

    final leftWall = Path()
      ..moveTo(size.width * 0.50 - innerBottomGap, _lerp(platformTopY + size.height * 0.08, platformBottomY, wallReveal))
      ..lineTo(vp.dx - innerTopGap, platformTopY)
      ..lineTo(vp.dx - innerTopGap + size.width * 0.010, platformTopY + size.height * 0.020)
      ..lineTo(
        size.width * 0.50 - innerBottomGap + size.width * 0.034,
        _lerp(platformTopY + size.height * 0.08, platformBottomY, wallReveal),
      )
      ..close();
    final rightWall = Path()
      ..moveTo(size.width * 0.50 + innerBottomGap, _lerp(platformTopY + size.height * 0.08, platformBottomY, wallReveal))
      ..lineTo(vp.dx + innerTopGap, platformTopY)
      ..lineTo(vp.dx + innerTopGap - size.width * 0.010, platformTopY + size.height * 0.020)
      ..lineTo(
        size.width * 0.50 + innerBottomGap - size.width * 0.034,
        _lerp(platformTopY + size.height * 0.08, platformBottomY, wallReveal),
      )
      ..close();
    if (wallReveal > 0) {
      final wallPaint = Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: <Color>[
            const Color(0xFF7D8285).withOpacity(0.14 + wallReveal * 0.34),
            const Color(0xFF55585A).withOpacity(0.24 + wallReveal * 0.30),
          ],
        ).createShader(
          Rect.fromLTWH(0, platformTopY, size.width, platformBottomY - platformTopY),
        );
      canvas.drawPath(leftWall, wallPaint);
      canvas.drawPath(rightWall, wallPaint);
    }

    final topLinePaint = Paint()
      ..color = Colors.white.withOpacity(0.06 + platformReveal * 0.20)
      ..strokeWidth = _lerp(1.0, 2.6, closeness)
      ..strokeCap = StrokeCap.round;
    canvas.drawLine(
      Offset(leftOuterTopX, outerTopY),
      Offset(vp.dx - innerTopGap, platformTopY),
      topLinePaint,
    );
    canvas.drawLine(
      Offset(rightOuterTopX, outerTopY),
      Offset(vp.dx + innerTopGap, platformTopY),
      topLinePaint,
    );

    final edgePaint = Paint()
      ..color = const Color(0xFFE6C84D).withOpacity(0.45 + platformReveal * 0.55)
      ..strokeWidth = _lerp(2.0, 7.0, closeness)
      ..strokeCap = StrokeCap.round;
    canvas.drawLine(
      Offset(size.width * 0.50 - innerBottomGap, platformBottomY),
      Offset(vp.dx - innerTopGap, platformTopY),
      edgePaint,
    );
    canvas.drawLine(
      Offset(size.width * 0.50 + innerBottomGap, platformBottomY),
      Offset(vp.dx + innerTopGap, platformTopY),
      edgePaint,
    );

    _drawStationPillars(
      canvas,
      size,
      closeness,
      platformTopY,
      platformBottomY,
      pillarReveal,
    );
    _drawStationDetails(
      canvas,
      size,
      closeness,
      platformTopY,
      signReveal,
      benchReveal,
    );
  }

  void _drawStationPillars(
    Canvas canvas,
    Size size,
    double closeness,
    double platformTopY,
    double platformBottomY,
    double pillarReveal,
  ) {
    if (pillarReveal <= 0) {
      return;
    }

    final pillarPaint = Paint()..strokeCap = StrokeCap.round;
    final highlightPaint = Paint()..strokeCap = StrokeCap.round;
    final lampPaint = Paint()..strokeCap = StrokeCap.round;

    for (int i = 0; i < 6; i++) {
      final rawT = (i + 1) / 6.7;
      final t = rawT * rawT;
      final y = _lerp(
        platformTopY + size.height * 0.022,
        platformBottomY - size.height * 0.11,
        t,
      );
      final sideGap = _lerp(size.width * 0.068, size.width * 0.315, t);
      final pillarHeight = _lerp(
        size.height * 0.030,
        _lerp(size.height * 0.08, size.height * 0.22, t),
        pillarReveal,
      );
      final stroke = _lerp(1.4, 8.0, t) *
          (0.40 + pillarReveal * 0.60) *
          (0.82 + closeness * 0.18);
      final pillarOpacity = (0.18 + t * 0.42) * pillarReveal;

      for (final side in <double>[-1, 1]) {
        final x = size.width * 0.50 + side * sideGap;
        pillarPaint.strokeWidth = stroke;
        pillarPaint.color = const Color(0xFF5E666A).withOpacity(pillarOpacity);
        highlightPaint.strokeWidth = stroke * 0.26;
        highlightPaint.color =
            Colors.white.withOpacity((0.10 + pillarReveal * 0.22) * pillarReveal);
        canvas.drawLine(Offset(x, y), Offset(x, y - pillarHeight), pillarPaint);
        lampPaint.strokeWidth = stroke * 0.46;
        lampPaint.color = const Color(0xFFCECFB8)
            .withOpacity(0.15 + pillarReveal * 0.65);
        canvas.drawLine(
          Offset(x, y - pillarHeight),
          Offset(x - side * size.width * 0.016, y - pillarHeight),
          lampPaint,
        );
        canvas.drawCircle(
          Offset(x - side * size.width * 0.016, y - pillarHeight),
          stroke * 0.38,
          Paint()
            ..color = const Color(0xFFFFEDB2)
                .withOpacity(0.16 + pillarReveal * 0.48),
        );
        canvas.drawLine(
          Offset(x - side * stroke * 0.28, y),
          Offset(x - side * stroke * 0.28, y - pillarHeight),
          highlightPaint,
        );
      }
    }
  }

  void _drawStationDetails(
    Canvas canvas,
    Size size,
    double closeness,
    double platformTopY,
    double signReveal,
    double benchReveal,
  ) {
    if (signReveal <= 0) {
      return;
    }

    final signWidth = _lerp(size.width * 0.10, size.width * 0.30, signReveal);
    final signHeight =
        _lerp(size.height * 0.022, size.height * 0.070, signReveal);
    final signCenter =
        Offset(size.width * 0.50, platformTopY - signHeight * 0.92);
    final signRect = Rect.fromCenter(
      center: signCenter,
      width: signWidth,
      height: signHeight,
    );

    canvas.drawRRect(
      RRect.fromRectAndRadius(signRect, const Radius.circular(8)),
      Paint()..color = const Color(0xFFEFF4F8).withOpacity(0.30 + signReveal * 0.65),
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(signRect, const Radius.circular(8)),
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = _lerp(1.0, 3.0, closeness)
        ..color = const Color(0xFF2E5E8C).withOpacity(0.28 + signReveal * 0.72),
    );

    final signPostPaint = Paint()
      ..color = const Color(0xFF6C7479).withOpacity(0.18 + signReveal * 0.44)
      ..strokeWidth = _lerp(1.0, 3.0, signReveal)
      ..strokeCap = StrokeCap.round;
    final postBottomY = platformTopY + size.height * 0.06;
    canvas.drawLine(
      Offset(signCenter.dx - signWidth * 0.26, signRect.bottom),
      Offset(signCenter.dx - signWidth * 0.22, postBottomY),
      signPostPaint,
    );
    canvas.drawLine(
      Offset(signCenter.dx + signWidth * 0.26, signRect.bottom),
      Offset(signCenter.dx + signWidth * 0.22, postBottomY),
      signPostPaint,
    );

    final lampReveal = _easeOut(_interval(signReveal, 0.36, 1.0));
    final lampPaint = Paint()
      ..color = const Color(0xFFFFF2A6).withOpacity(0.20 + lampReveal * 0.52);
    for (final x in <double>[0.28, 0.72]) {
      canvas.drawOval(
        Rect.fromCenter(
          center: Offset(size.width * x, platformTopY - size.height * 0.045),
          width: signHeight * (0.45 + lampReveal * 0.50),
          height: signHeight * (0.16 + lampReveal * 0.22),
        ),
        lampPaint,
      );
    }

    if (benchReveal <= 0) {
      return;
    }

    final benchPaint = Paint()..color = const Color(0xFF7B4D37);
    final benchY = _lerp(size.height * 0.58, size.height * 0.72, closeness);
    for (final side in <double>[-1, 1]) {
      final x = size.width * 0.50 + side * size.width * 0.36;
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromCenter(
            center: Offset(x, benchY),
            width: size.width * 0.12,
            height: size.height * 0.018,
          ),
          const Radius.circular(5),
        ),
        benchPaint..color = const Color(0xFF7B4D37).withOpacity(benchReveal),
      );
      canvas.drawRect(
        Rect.fromLTWH(
          x - size.width * 0.050,
          benchY + size.height * 0.008,
          size.width * 0.008,
          size.height * 0.045,
        ),
        benchPaint,
      );
      canvas.drawRect(
        Rect.fromLTWH(
          x + size.width * 0.042,
          benchY + size.height * 0.008,
          size.width * 0.008,
          size.height * 0.045,
        ),
        benchPaint,
      );
    }
  }

  void _drawCabFrame(Canvas canvas, Size size) {
    final framePaint = Paint()..color = const Color(0xFF161A1D);
    final glassShadePaint = Paint()
      ..shader = LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: <Color>[
          Colors.transparent,
          Colors.black.withOpacity(0.16),
        ],
      ).createShader(Rect.fromLTWH(0, 0, size.width, size.height));

    canvas.drawRect(
        Rect.fromLTWH(0, 0, size.width, size.height), glassShadePaint);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromLTWH(0, size.height * 0.85, size.width, size.height * 0.18),
        const Radius.circular(22),
      ),
      framePaint,
    );
    canvas.drawRect(
        Rect.fromLTWH(0, 0, size.width, size.height * 0.035), framePaint);
    canvas.drawRect(
        Rect.fromLTWH(0, 0, size.width * 0.035, size.height), framePaint);
    canvas.drawRect(
      Rect.fromLTWH(size.width * 0.965, 0, size.width * 0.035, size.height),
      framePaint,
    );
  }

  double _lerp(double a, double b, double t) {
    return a + (b - a) * t;
  }

  double _wrap01(double value) {
    final wrapped = value % 1.0;
    return wrapped < 0 ? wrapped + 1.0 : wrapped;
  }

  double _interval(double t, double start, double end) {
    if (t <= start) {
      return 0.0;
    }
    if (t >= end) {
      return 1.0;
    }
    return (t - start) / (end - start);
  }

  double _easeOut(double t) {
    final clamped = t.clamp(0.0, 1.0).toDouble();
    final inverse = 1.0 - clamped;
    return 1.0 - inverse * inverse * inverse;
  }

  double _easeInOut(double t) {
    final clamped = t.clamp(0.0, 1.0).toDouble();
    return clamped * clamped * (3.0 - 2.0 * clamped);
  }

  @override
  bool shouldRepaint(covariant _RealisticSceneryPainter oldDelegate) {
    return oldDelegate.speedKmh != speedKmh ||
        oldDelegate.distanceToStation != distanceToStation ||
        oldDelegate.sceneryOffset != sceneryOffset;
  }
}
