package vn.nhip.ngay;

import android.app.NotificationManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

public class Tick extends BroadcastReceiver {
    @Override public void onReceive(Context c, Intent i) {
        if (Keep.DONE.equals(i.getAction())) {
            String id = i.getStringExtra("id");
            if (id != null) Keep.take(c, id);
            int code = i.getIntExtra("code", 0);
            if (code >= 100) ((NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE)).cancel(code);
            Main.nudge();
        } else if (Keep.POM.equals(i.getAction())) {
            Keep.ring(c);
            Keep.tapPom(c);
            Main.nudge();
        } else {
            Keep.ring(c);
        }
        Keep.draw(c);
        Keep.arm(c);
    }
}
