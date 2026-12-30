package vn.nhip.ngay;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.os.Bundle;

/** The shopping list on the Home screen. */
public class Shop extends AppWidgetProvider {
    @Override public void onUpdate(Context c, AppWidgetManager wm, int[] ids) { Keep.drawShop(c); }

    @Override public void onAppWidgetOptionsChanged(Context c, AppWidgetManager wm, int id, Bundle o) { Keep.drawShop(c); }
}
