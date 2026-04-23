import 'package:flutter_test/flutter_test.dart';

import 'package:toddler_train_app/main.dart';

void main() {
  testWidgets('home screen appears', (WidgetTester tester) async {
    await tester.pumpWidget(const ToddlerTrainApp());

    expect(find.text('でんしゃであそぼう！'), findsOneWidget);
    expect(find.text('あそぶ'), findsOneWidget);
  });
}
