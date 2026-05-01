import 'package:flutter/material.dart';

enum TrainType {
  hayabusa,
  hinotori,
  laview,
  ikoma,
  tobu,
  doctorYellow,
}

extension TrainTypeX on TrainType {
  String get label {
    switch (this) {
      case TrainType.hayabusa:
        return '\u30cf\u30e4\u30d6\u30b5';
      case TrainType.hinotori:
        return '\u3072\u306e\u3068\u308a';
      case TrainType.laview:
        return '\u30e9\u30d3\u30e5\u30fc';
      case TrainType.ikoma:
        return '\u3053\u307e\u3061';
      case TrainType.tobu:
        return '\u6771\u6b66\u6771\u4e0a\u7dda';
      case TrainType.doctorYellow:
        return '\u30c9\u30af\u30bf\u30fc\u30a4\u30a8\u30ed\u30fc';
    }
  }

  Color get bodyColor {
    switch (this) {
      case TrainType.hayabusa:
        return const Color(0xFF1A9B84);
      case TrainType.hinotori:
        return const Color(0xFFB43A38);
      case TrainType.laview:
        return const Color(0xFFC9D0DA);
      case TrainType.ikoma:
        return const Color(0xFFF28C28);
      case TrainType.tobu:
        return const Color(0xFF3A76D2);
      case TrainType.doctorYellow:
        return const Color(0xFFF1C933);
    }
  }

  Color get accentColor {
    switch (this) {
      case TrainType.hayabusa:
        return const Color(0xFFEBF7F3);
      case TrainType.hinotori:
        return const Color(0xFFF5D6AE);
      case TrainType.laview:
        return const Color(0xFF545B64);
      case TrainType.ikoma:
        return const Color(0xFFFAF4E8);
      case TrainType.tobu:
        return const Color(0xFFEAF3FF);
      case TrainType.doctorYellow:
        return const Color(0xFF2F64BB);
    }
  }

  Color get stripeColor {
    switch (this) {
      case TrainType.hayabusa:
        return const Color(0xFFE6F4EF);
      case TrainType.hinotori:
        return const Color(0xFFF4C57A);
      case TrainType.laview:
        return const Color(0xFFF3D84B);
      case TrainType.ikoma:
        return const Color(0xFFFBEED9);
      case TrainType.tobu:
        return const Color(0xFFF5F9FF);
      case TrainType.doctorYellow:
        return const Color(0xFF2D63B6);
    }
  }
}
