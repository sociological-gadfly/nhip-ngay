package vn.nhip.ngay;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;

/** The Home screen widget. */
public class Card extends AppWidgetProvider {
    @Override public void onUpdate(Context c, AppWidgetManager wm, int[] ids) {
        Keep.draw(c);
        Keep.arm(c);
    }
}
