import 'package:flutter_test/flutter_test.dart';

import 'package:unit_price_compare_app/main.dart';

void main() {
  testWidgets('shows initial comparison screen', (WidgetTester tester) async {
    await tester.pumpWidget(const UnitPriceComparisonApp());

    expect(find.text('どっちが安い？単価比較'), findsOneWidget);
    expect(find.text('商品A'), findsOneWidget);
    expect(find.text('商品B'), findsOneWidget);
    expect(find.text('比較には2件以上の数量入力が必要です'), findsOneWidget);
  });
}
