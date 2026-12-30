package vn.nhip.ngay;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;

/** The focus timer on the Home screen. */
public class Focus extends AppWidgetProvider {
    @Override public void onUpdate(Context c, AppWidgetManager wm, int[] ids) {
        Keep.drawPom(c);
        Keep.arm(c);
    }
}
