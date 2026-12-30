package vn.nhip.ngay;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;

/** Glasses of water on the Home screen. */
public class Water extends AppWidgetProvider {
    @Override public void onUpdate(Context c, AppWidgetManager wm, int[] ids) {
        Keep.drawWater(c);
        Keep.arm(c);
    }
}
