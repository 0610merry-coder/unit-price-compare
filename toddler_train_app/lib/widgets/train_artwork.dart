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

class TrainArtwork extends StatelessWidget {
  const TrainArtwork({
    super.key,
    required this.trainType,
    this.width = 220,
  });

  final TrainType trainType;
  final double width;

  @override
  Widget build(BuildContext context) {
    final double height =
        trainType == TrainType.tobu ? width * 0.34 : width * 0.31;
    return SizedBox(
      width: width,
      height: height,
      child: CustomPaint(
        painter: _ArtworkPainter(trainType),
      ),
    );
  }
}

class _ArtworkPainter extends CustomPainter {
  const _ArtworkPainter(this.trainType);

  final TrainType trainType;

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
  bool shouldRepaint(covariant _ArtworkPainter oldDelegate) {
    return oldDelegate.trainType != trainType;
  }
}
