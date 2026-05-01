import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../models/train_type.dart';
import '../train_painters_preview.dart'
    show
        DoctorYellowPainter,
        HayabusaPainter,
        HinotoriPainter,
        KomachiPainter,
        LaviewPainter,
        TobuTojoPainter;

class TrainView extends StatelessWidget {
  const TrainView({
    super.key,
    required this.trainType,
    this.travelDistance = 0,
    this.previewMode = false,
    this.highlightStation = false,
    this.showHornBubble = false,
    this.message,
  });

  final TrainType trainType;
  final double travelDistance;
  final bool previewMode;
  final bool highlightStation;
  final bool showHornBubble;
  final String? message;

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        final spec = _trainLayoutSpec(trainType, previewMode);
        final trainWidth = previewMode
            ? math.min(
                constraints.maxWidth * spec.widthFactor,
                spec.maxWidth,
              )
            : math.min(
                constraints.maxWidth * spec.widthFactor,
                spec.maxWidth,
              );
        final trainHeight = previewMode
            ? math.min(
                constraints.maxHeight * spec.heightFactor,
                spec.maxHeight,
              )
            : math.min(
                constraints.maxHeight * spec.heightFactor,
                spec.maxHeight,
              );
        final trainX = previewMode
            ? (constraints.maxWidth - trainWidth) / 2
            : (travelDistance % (constraints.maxWidth + trainWidth)) -
                trainWidth;
        final railY = constraints.maxHeight * 0.80;
        final trainY = previewMode
            ? constraints.maxHeight * spec.previewTopFactor
            : railY - trainHeight * spec.wheelBottomFactor;
        final hornLeft = math.max(
          12.0,
          math.min(
            constraints.maxWidth - 108.0,
            trainX + trainWidth * 0.82,
          ),
        );

        return ClipRRect(
          borderRadius: BorderRadius.circular(30),
          child: Stack(
            children: [
              Positioned.fill(
                child: CustomPaint(
                  painter: _PlayfieldPainter(
                    highlightStation: highlightStation,
                    previewMode: previewMode,
                    travelDistance: previewMode ? 0 : travelDistance,
                  ),
                ),
              ),
              if (message != null && message!.isNotEmpty)
                Align(
                  alignment: Alignment.topCenter,
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: DecoratedBox(
                      decoration: BoxDecoration(
                        color: Colors.white.withOpacity(0.88),
                        borderRadius: BorderRadius.circular(999),
                      ),
                      child: Padding(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 18,
                          vertical: 10,
                        ),
                        child: Text(
                          message!,
                          style: const TextStyle(
                            fontSize: 22,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                      ),
                    ),
                  ),
                ),
              if (showHornBubble)
                Positioned(
                  left: hornLeft,
                  top: math.max(18.0, trainY - 52.0),
                  child: const _Bubble(text: '\u30dd\u30c3\u30dd\u30fc\uff01'),
                ),
              Positioned(
                left: trainX,
                top: trainY,
                child: SizedBox(
                  width: trainWidth,
                  height: trainHeight,
                  child: CustomPaint(
                    painter: _TrainPainter(
                      trainType: trainType,
                      previewMode: previewMode,
                    ),
                  ),
                ),
              ),
            ],
          ),
        );
      },
    );
  }
}

class _TrainLayoutSpec {
  const _TrainLayoutSpec({
    required this.widthFactor,
    required this.maxWidth,
    required this.heightFactor,
    required this.maxHeight,
    required this.wheelBottomFactor,
    required this.previewTopFactor,
  });

  final double widthFactor;
  final double maxWidth;
  final double heightFactor;
  final double maxHeight;
  final double wheelBottomFactor;
  final double previewTopFactor;
}

_TrainLayoutSpec _trainLayoutSpec(TrainType trainType, bool previewMode) {
  switch (trainType) {
    case TrainType.tobu:
      return _TrainLayoutSpec(
        widthFactor: previewMode ? 0.76 : 0.56,
        maxWidth: previewMode ? 230.0 : 290.0,
        heightFactor: previewMode ? 0.54 : 0.34,
        maxHeight: previewMode ? 118.0 : 150.0,
        wheelBottomFactor: 0.78,
        previewTopFactor: 0.23,
      );
    case TrainType.hayabusa:
    case TrainType.hinotori:
    case TrainType.laview:
    case TrainType.ikoma:
    case TrainType.doctorYellow:
      return _TrainLayoutSpec(
        widthFactor: previewMode ? 0.84 : 0.64,
        maxWidth: previewMode ? 270.0 : 340.0,
        heightFactor: previewMode ? 0.58 : 0.35,
        maxHeight: previewMode ? 124.0 : 154.0,
        wheelBottomFactor: 0.77,
        previewTopFactor: 0.20,
      );
  }
}

class _Bubble extends StatelessWidget {
  const _Bubble({required this.text});

  final String text;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(20),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.12),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Text(
        text,
        style: const TextStyle(
          fontSize: 20,
          fontWeight: FontWeight.w800,
        ),
      ),
    );
  }
}

class _PlayfieldPainter extends CustomPainter {
  const _PlayfieldPainter({
    required this.highlightStation,
    required this.previewMode,
    required this.travelDistance,
  });

  final bool highlightStation;
  final bool previewMode;
  final double travelDistance;

  @override
  void paint(Canvas canvas, Size size) {
    final double farScroll =
        previewMode ? 0 : (travelDistance * 0.08) % size.width;
    final double mountainScroll =
        previewMode ? 0 : (travelDistance * 0.14) % size.width;
    final double cityScroll =
        previewMode ? 0 : (travelDistance * 0.18) % (size.width * 0.45);
    final double poleScroll = previewMode ? 0 : (travelDistance * 0.48) % 140;
    final double fenceScroll = previewMode ? 0 : (travelDistance * 0.72) % 30;
    final double sleeperScroll = previewMode ? 0 : (travelDistance * 0.96) % 26;

    final skyRect = Rect.fromLTWH(0, 0, size.width, size.height);
    final skyPaint = Paint()
      ..shader = const LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: [
          Color(0xFF7EC9F5),
          Color(0xFFDCEEFF),
          Color(0xFFFBE2B4),
        ],
      ).createShader(skyRect);

    canvas.drawRect(skyRect, skyPaint);

    final sunCenter = Offset(size.width * 0.14, size.height * 0.18);
    final sunRadius = math.min(size.width, size.height) * 0.09;
    canvas.drawCircle(
      sunCenter,
      sunRadius,
      Paint()
        ..shader = RadialGradient(
          colors: <Color>[
            const Color(0xFFFFF3B0),
            const Color(0xFFFFD867),
            const Color(0xFFFFD867).withOpacity(0.05),
          ],
          stops: const <double>[0.0, 0.55, 1.0],
        ).createShader(
          Rect.fromCircle(center: sunCenter, radius: sunRadius * 1.5),
        ),
    );

    final cloudPaint = Paint()..color = Colors.white.withOpacity(0.78);
    _drawCloud(
      canvas,
      Offset(
        size.width * 0.32 - farScroll * 0.16,
        size.height * 0.20,
      ),
      18,
      cloudPaint,
    );
    _drawCloud(
      canvas,
      Offset(
        size.width * 0.72 - farScroll * 0.10,
        size.height * 0.12,
      ),
      16,
      cloudPaint,
    );

    _drawMountainLayer(
      canvas,
      size,
      scrollX: -farScroll,
      color: const Color(0xFFC7D8E5),
      topHeight: 0.46,
      midHeight: 0.58,
      peak1: 0.26,
      peak2: 0.34,
    );
    _drawMountainLayer(
      canvas,
      size,
      scrollX: -mountainScroll,
      color: const Color(0xFFA0BAC8),
      topHeight: 0.52,
      midHeight: 0.64,
      peak1: 0.36,
      peak2: 0.42,
    );

    if (!previewMode) {
      _drawCityBand(canvas, size, -cityScroll);
      _drawPoleLayer(canvas, size, -poleScroll);
    }

    final grassRect =
        Rect.fromLTWH(0, size.height * 0.68, size.width, size.height * 0.32);
    canvas.drawRect(
      grassRect,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: const <Color>[
            Color(0xFF7FB46D),
            Color(0xFF6D9B58),
            Color(0xFF5E874D),
          ],
        ).createShader(grassRect),
    );

    canvas.drawPath(
      Path()
        ..moveTo(0, size.height * 0.69)
        ..quadraticBezierTo(
          size.width * 0.24,
          size.height * 0.63,
          size.width * 0.44,
          size.height * 0.69,
        )
        ..quadraticBezierTo(
          size.width * 0.70,
          size.height * 0.61,
          size.width,
          size.height * 0.69,
        )
        ..lineTo(size.width, size.height)
        ..lineTo(0, size.height)
        ..close(),
      Paint()..color = const Color(0xFF7EA25C).withOpacity(0.42),
    );

    if (!previewMode) {
      _drawFence(canvas, size, -fenceScroll);
    }
    _drawTrack(canvas, size, -sleeperScroll);

    if (!previewMode && highlightStation) {
      _drawStation(canvas, size);
    }
  }

  void _drawCloud(Canvas canvas, Offset center, double radius, Paint paint) {
    canvas.drawCircle(center.translate(-radius * 0.8, 0), radius * 0.8, paint);
    canvas.drawCircle(center, radius, paint);
    canvas.drawCircle(
        center.translate(radius * 0.9, radius * 0.1), radius * 0.75, paint);
  }

  void _drawMountainLayer(
    Canvas canvas,
    Size size, {
    required double scrollX,
    required Color color,
    required double topHeight,
    required double midHeight,
    required double peak1,
    required double peak2,
  }) {
    final paint = Paint()..color = color;
    for (double baseX = scrollX - size.width;
        baseX < size.width * 2;
        baseX += size.width) {
      final path = Path()
        ..moveTo(baseX, size.height * midHeight)
        ..quadraticBezierTo(
          baseX + size.width * 0.18,
          size.height * peak1,
          baseX + size.width * 0.38,
          size.height * midHeight,
        )
        ..quadraticBezierTo(
          baseX + size.width * 0.54,
          size.height * topHeight,
          baseX + size.width * 0.72,
          size.height * midHeight,
        )
        ..quadraticBezierTo(
          baseX + size.width * 0.88,
          size.height * peak2,
          baseX + size.width,
          size.height * midHeight,
        )
        ..lineTo(baseX + size.width, size.height)
        ..lineTo(baseX, size.height)
        ..close();
      canvas.drawPath(path, paint);
    }
  }

  void _drawCityBand(Canvas canvas, Size size, double scrollX) {
    final buildingPaint = Paint()..color = const Color(0xFF8E9CA8);
    final rooftopPaint = Paint()..color = const Color(0xFF6C7780);
    final windowPaint = Paint()..color = const Color(0xFFDCE8F2);

    for (double baseX = scrollX - 120; baseX < size.width + 140; baseX += 72) {
      final width = 34 + ((baseX / 18).abs().floor() % 3) * 12;
      final height = 42 + ((baseX / 24).abs().floor() % 4) * 10;
      final left = baseX;
      final top = size.height * 0.58 - height;

      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(left, top, width.toDouble(), height.toDouble()),
          const Radius.circular(4),
        ),
        buildingPaint,
      );
      canvas.drawRect(
        Rect.fromLTWH(left, top - 4, width.toDouble(), 4),
        rooftopPaint,
      );

      for (double x = left + 6; x < left + width - 6; x += 10) {
        for (double y = top + 8; y < top + height - 8; y += 12) {
          canvas.drawRRect(
            RRect.fromRectAndRadius(
              Rect.fromLTWH(x, y, 4, 6),
              const Radius.circular(2),
            ),
            windowPaint,
          );
        }
      }
    }
  }

  void _drawPoleLayer(Canvas canvas, Size size, double scrollX) {
    final polePaint = Paint()
      ..color = const Color(0xFF6F747B)
      ..strokeWidth = 3.4
      ..strokeCap = StrokeCap.round;
    final wirePaint = Paint()
      ..color = const Color(0xFF666D73).withOpacity(0.85)
      ..strokeWidth = 1.8;

    for (double x = scrollX - 40; x < size.width + 80; x += 140) {
      final top = size.height * 0.32;
      final base = size.height * 0.74;
      canvas.drawLine(Offset(x, top), Offset(x, base), polePaint);
      canvas.drawLine(
        Offset(x - 12, size.height * 0.42),
        Offset(x + 22, size.height * 0.42),
        polePaint,
      );
      canvas.drawLine(
        Offset(x + 18, size.height * 0.42),
        Offset(x + 18, size.height * 0.74),
        polePaint,
      );
    }

    canvas.drawPath(
      Path()
        ..moveTo(scrollX - 80, size.height * 0.38)
        ..quadraticBezierTo(
          size.width * 0.25,
          size.height * 0.35,
          size.width * 0.52,
          size.height * 0.38,
        )
        ..quadraticBezierTo(
          size.width * 0.78,
          size.height * 0.35,
          size.width + 120,
          size.height * 0.38,
        ),
      wirePaint,
    );
    canvas.drawLine(
      Offset(scrollX - 80, size.height * 0.42),
      Offset(size.width + 120, size.height * 0.42),
      wirePaint,
    );
  }

  void _drawFence(Canvas canvas, Size size, double scrollX) {
    final fencePaint = Paint()
      ..color = const Color(0xFFD7DADF)
      ..strokeWidth = 2.0;

    final fenceTop = size.height * 0.72;
    final fenceBottom = size.height * 0.78;

    canvas.drawLine(
      Offset(0, fenceTop),
      Offset(size.width, fenceTop),
      fencePaint,
    );
    canvas.drawLine(
      Offset(0, fenceBottom),
      Offset(size.width, fenceBottom),
      fencePaint,
    );

    for (double x = scrollX - 30; x < size.width + 30; x += 30) {
      canvas.drawLine(
        Offset(x, fenceTop),
        Offset(x + 10, fenceBottom),
        fencePaint,
      );
      canvas.drawLine(
        Offset(x + 10, fenceTop),
        Offset(x, fenceBottom),
        fencePaint,
      );
    }
  }

  void _drawTrack(Canvas canvas, Size size, double sleeperScroll) {
    final ballastRect =
        Rect.fromLTWH(0, size.height * 0.76, size.width, size.height * 0.16);
    canvas.drawRect(
      ballastRect,
      Paint()
        ..shader = LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: const <Color>[
            Color(0xFFC9CACD),
            Color(0xFFA8A9AE),
            Color(0xFF898B90),
          ],
        ).createShader(ballastRect),
    );

    final railPaint = Paint()
      ..color = const Color(0xFF666666)
      ..strokeWidth = 4
      ..strokeCap = StrokeCap.round;
    final sleeperPaint = Paint()
      ..color = const Color(0xFF80593B)
      ..strokeWidth = 6
      ..strokeCap = StrokeCap.round;

    final upperRailY = size.height * 0.80;
    final lowerRailY = upperRailY + 18;

    canvas.drawLine(
      Offset(0, upperRailY),
      Offset(size.width, upperRailY),
      railPaint,
    );
    canvas.drawLine(
      Offset(0, lowerRailY),
      Offset(size.width, lowerRailY),
      railPaint,
    );

    for (double x = sleeperScroll - 26; x < size.width + 26; x += 26) {
      canvas.drawLine(
        Offset(x, upperRailY - 3),
        Offset(x + 12, lowerRailY + 4),
        sleeperPaint,
      );
    }
  }

  void _drawStation(Canvas canvas, Size size) {
    final Paint outlinePaint = Paint()
      ..color = const Color(0xFF171717)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 3;
    final Paint roofPaint = Paint()..color = const Color(0xFF9A654C);
    final Paint wallPaint = Paint()..color = const Color(0xFFF4F1EA);
    final Paint platformPaint = Paint()..color = const Color(0xFFB9B9B9);
    final Paint canopyPaint = Paint()..color = const Color(0xFFB85A41);
    final Paint shrubPaint = Paint()..color = const Color(0xFF2F6F4F);
    final Paint signPaint = Paint()..color = const Color(0xFF53D1A1);

    final Rect platformRect = Rect.fromLTWH(
      size.width * 0.66,
      size.height * 0.66,
      size.width * 0.28,
      size.height * 0.045,
    );
    final Rect buildingRect = Rect.fromLTWH(
      size.width * 0.80,
      size.height * 0.45,
      size.width * 0.11,
      size.height * 0.18,
    );
    final Path roofPath = Path()
      ..moveTo(buildingRect.left - size.width * 0.04,
          buildingRect.top + size.height * 0.03)
      ..lineTo(buildingRect.center.dx, buildingRect.top - size.height * 0.09)
      ..lineTo(buildingRect.right + size.width * 0.05,
          buildingRect.top + size.height * 0.03)
      ..lineTo(buildingRect.right + size.width * 0.03,
          buildingRect.top + size.height * 0.055)
      ..lineTo(buildingRect.center.dx, buildingRect.top - size.height * 0.055)
      ..lineTo(buildingRect.left - size.width * 0.02,
          buildingRect.top + size.height * 0.055)
      ..close();
    final Path canopyPath = Path()
      ..moveTo(size.width * 0.69, size.height * 0.50)
      ..lineTo(size.width * 0.92, size.height * 0.50)
      ..lineTo(size.width * 0.95, size.height * 0.57)
      ..lineTo(size.width * 0.72, size.height * 0.575)
      ..close();

    canvas.drawRect(platformRect, platformPaint);
    canvas.drawRect(
      Rect.fromLTWH(
        platformRect.left,
        platformRect.top - size.height * 0.004,
        platformRect.width,
        size.height * 0.004,
      ),
      Paint()..color = const Color(0xFFF2D24E),
    );
    canvas.drawRect(buildingRect, wallPaint);
    canvas.drawPath(roofPath, roofPaint);
    canvas.drawPath(canopyPath, canopyPaint);

    final Rect signRect = Rect.fromLTWH(
      buildingRect.left + size.width * 0.014,
      buildingRect.top + size.height * 0.022,
      size.width * 0.072,
      size.height * 0.042,
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(signRect, const Radius.circular(5)),
      signPaint,
    );

    final Rect leftDoor = Rect.fromLTWH(
      buildingRect.left + size.width * 0.020,
      buildingRect.bottom - size.height * 0.070,
      size.width * 0.018,
      size.height * 0.070,
    );
    final Rect rightDoor = Rect.fromLTWH(
      buildingRect.left + size.width * 0.048,
      buildingRect.bottom - size.height * 0.070,
      size.width * 0.018,
      size.height * 0.070,
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(leftDoor, const Radius.circular(4)),
      Paint()..color = const Color(0xFF9E9E9E),
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(rightDoor, const Radius.circular(4)),
      Paint()..color = const Color(0xFF9E9E9E),
    );

    for (final double x in <double>[
      size.width * 0.76,
      size.width * 0.83,
      size.width * 0.89,
    ]) {
      canvas.drawCircle(
        Offset(x, size.height * 0.585),
        size.height * 0.020,
        Paint()..color = const Color(0xFFFF9648),
      );
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromCenter(
            center: Offset(x, size.height * 0.620),
            width: size.width * 0.024,
            height: size.height * 0.026,
          ),
          const Radius.circular(8),
        ),
        Paint()..color = const Color(0xFFFF9648),
      );
    }

    final Path shrubPath = Path()
      ..moveTo(size.width * 0.65, size.height * 0.73);
    for (int i = 0; i < 8; i++) {
      final double left = size.width * 0.65 + i * size.width * 0.035;
      shrubPath.quadraticBezierTo(
        left + size.width * 0.017,
        size.height * 0.685,
        left + size.width * 0.035,
        size.height * 0.73,
      );
    }
    shrubPath
      ..lineTo(size.width * 0.94, size.height * 0.75)
      ..lineTo(size.width * 0.65, size.height * 0.75)
      ..close();
    canvas.drawPath(shrubPath, shrubPaint);

    canvas.drawPath(roofPath, outlinePaint);
    canvas.drawRect(buildingRect, outlinePaint);
    canvas.drawPath(canopyPath, outlinePaint);
    canvas.drawRect(platformRect, outlinePaint);
    canvas.drawRRect(
      RRect.fromRectAndRadius(signRect, const Radius.circular(5)),
      outlinePaint,
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(leftDoor, const Radius.circular(4)),
      outlinePaint,
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(rightDoor, const Radius.circular(4)),
      outlinePaint,
    );
  }

  @override
  bool shouldRepaint(covariant _PlayfieldPainter oldDelegate) {
    return oldDelegate.highlightStation != highlightStation ||
        oldDelegate.previewMode != previewMode ||
        oldDelegate.travelDistance != travelDistance;
  }
}

class _TrainPainter extends CustomPainter {
  const _TrainPainter({
    required this.trainType,
    required this.previewMode,
  });

  final TrainType trainType;
  final bool previewMode;

  @override
  void paint(Canvas canvas, Size size) {
    _resolvePainter().paint(canvas, size);
  }

  CustomPainter _resolvePainter() {
    switch (trainType) {
      case TrainType.hayabusa:
        return const HayabusaPainter();
      case TrainType.hinotori:
        return const HinotoriPainter();
      case TrainType.laview:
        return const LaviewPainter();
      case TrainType.ikoma:
        return const KomachiPainter();
      case TrainType.tobu:
        return const TobuTojoPainter();
      case TrainType.doctorYellow:
        return const DoctorYellowPainter();
    }
  }

  @override
  bool shouldRepaint(covariant _TrainPainter oldDelegate) {
    return oldDelegate.trainType != trainType ||
        oldDelegate.previewMode != previewMode;
  }
}
