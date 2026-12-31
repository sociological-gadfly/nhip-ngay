package vn.nhip.ngay;

import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RadialGradient;
import android.graphics.RectF;
import android.graphics.Shader;

/** Draws the tea tray and the incubator for the widgets, after the same plans as the page. No state is kept here. */
final class Art {
    private final Canvas c;
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private static final int TK = 0xFF8A5530, TD = 0xFF623A20, CR = 0xFFF4EFE2, IN = 0xFF1F251E, BS = 0xFFC99A3B, OC = 0xFFE0A92E, CEL = 0xFFA9C7B0;

    private Art(Canvas c) { this.c = c; }

    private void fill(int color) { p.setShader(null); p.setStyle(Paint.Style.FILL); p.setColor(color); }

    private void line(int color, float w) { p.setShader(null); p.setStyle(Paint.Style.STROKE); p.setStrokeCap(Paint.Cap.ROUND); p.setColor(color); p.setStrokeWidth(w); }

    private void round(float x, float y, float w, float h, float r, int color) { fill(color); c.drawRoundRect(new RectF(x, y, x + w, y + h), r, r, p); }

    private void oval(double x, double y, double a, double b, int color) { fill(color); c.drawOval(new RectF((float) (x - a), (float) (y - b), (float) (x + a), (float) (y + b)), p); }

    private static int in(long v, long lo, long hi) { return (int) Math.max(lo, Math.min(hi, v)); }

    /** One pot and as many cups as the goal. A full cup is still to drink; an empty one shows the flower inside. */
    static Bitmap tray(long goal, long had) {
        int n = in(goal, 1, 20), used = in(had, 0, n);
        Bitmap b = Bitmap.createBitmap(450, 363, Bitmap.Config.ARGB_8888);
        Canvas c = new Canvas(b);
        c.scale(1.5f, 1.5f);
        Art a = new Art(c);
        a.round(4, 2, 292, 232, 112, TD);
        a.round(10, 8, 280, 220, 106, TK);
        a.round(17, 15, 266, 206, 99, 0xFFA56A3F);
        float r = n <= 8 ? 21 : n <= 10 ? 18.5f : n <= 12 ? 16.5f : 13;
        int outer = n <= 12 ? n : 14;
        for (int i = 0; i < n; i++) {
            boolean in = i >= outer;
            int m = in ? n - outer : outer;
            double t = -Math.PI / 2 + (i - (in ? outer : 0)) * 2 * Math.PI / m + Math.PI / m;
            double x = 150 + (in ? 74 : n > 12 ? 115 : 104) * Math.cos(t), y = 118 + (in ? 53 : n > 12 ? 84 : 76) * Math.sin(t);
            a.oval(x + 1.5, y + 3, r, r, 0x381F251E);
            a.oval(x, y, r, r, CEL);
            a.oval(x, y, r - 2.5, r - 2.5, CR);
            if (i < used) {
                a.line(0xFF3F6FA8, Math.max(2.4f, r / 6));
                for (int q = 0; q < 5; q++) {
                    double d = -Math.PI / 2 + q * 2 * Math.PI / 5;
                    c.drawLine((float) (x + 2 * Math.cos(d)), (float) (y + 2 * Math.sin(d)), (float) (x + r * .42 * Math.cos(d)), (float) (y + r * .42 * Math.sin(d)), a.p);
                }
                a.oval(x, y, 2, 2, OC);
            } else {
                a.oval(x, y, r - 5, r - 5, 0xFF3F98A8);
                a.line(0xFFD3F0F0, 2.4f);
                float h = r * .5f;
                c.drawArc(new RectF((float) x - h, (float) y - h, (float) x + h, (float) y + h), 195, 70, false, a.p);
            }
        }
        c.save();
        if (n > 12) c.scale(.74f, .74f, 150, 118);
        Path s = new Path();
        s.moveTo(180, 96); s.lineTo(206, 78); s.lineTo(210, 86); s.lineTo(188, 112); s.close();
        a.fill(CEL);
        c.drawPath(s, a.p);
        a.line(TD, 6);
        c.drawArc(new RectF(98, 106, 134, 134), 90, 180, false, a.p);
        a.oval(150, 118, 37, 37, CEL);
        a.oval(150, 118, 22, 22, 0xFFBCD6C1);
        a.line(0xFF86AB92, 1.5f);
        c.drawCircle(150, 118, 22, a.p);
        a.oval(150, 118, 5.5, 5.5, BS);
        c.restore();
        return b;
    }

    private static final float[][] WIDE = {{-44, -88, 40, 17}, {44, -90, 40, 17}, {0, -104, 50, 20}, {-16, -84, 36, 14}, {22, -82, 34, 13}},
            ROUND = {{-26, -74, 30, 26}, {26, -76, 30, 26}, {0, -62, 34, 20}, {0, -102, 32, 27}},
            OPEN = {{-36, -66, 21, 15}, {38, -60, 19, 13}, {-12, -96, 23, 16}, {24, -88, 23, 16}, {2, -66, 17, 12}},
            BUSH = {{-18, -22, 19, 17}, {18, -22, 19, 17}, {0, -36, 26, 22}}, MAT = {{-24, -6, 24, 8}, {24, -6, 24, 8}, {0, -8, 34, 10}};

    /** stage 0: a seed, 1: a sprout, 2: a sapling, 3: grown, with flowers. */
    static Bitmap pod(String kind, int stage, boolean resting) {
        Bitmap b = Bitmap.createBitmap(390, 438, Bitmap.Config.ARGB_8888);
        Canvas c = new Canvas(b);
        c.scale(1.5f, 1.5f);
        Art a = new Art(c);
        String k = kind == null ? "" : kind;
        float[][] shape = k.equals("phuong") ? WIDE : k.equals("lang") ? ROUND : k.equals("quat") || k.equals("lai") ? BUSH : k.equals("gio") ? MAT : OPEN;
        int flower = k.equals("su") || k.equals("lai") ? 0xFFFFF6DA : k.equals("lang") ? 0xFFB685D6 : k.equals("phuong") ? 0xFFE0452C : k.equals("quat") ? 0xFFF08A24 : k.equals("gio") ? 0xFFEA5A8C : 0xFFF6C63C;
        float fit = shape == WIDE ? .76f : shape == BUSH ? 1.65f : shape == MAT ? 1.25f : 1.03f;
        a.line(BS, 6);
        c.drawLine(46, 214, 46, 146, a.p);
        c.drawLine(214, 214, 214, 146, a.p);
        Path dome = new Path();
        dome.moveTo(58, 204); dome.lineTo(58, 112); dome.cubicTo(58, 60, 90, 34, 130, 34); dome.cubicTo(170, 34, 202, 60, 202, 112); dome.lineTo(202, 204); dome.close();
        a.fill(0xFFC3CFC4);
        if (!resting) a.p.setShader(new RadialGradient(130, 120, 90, 0xF2F3FFE2, 0xB39ED8BD, Shader.TileMode.CLAMP));
        c.drawPath(dome, a.p);
        a.oval(130, 196, 56, 11, 0xFF5B3A22);
        a.oval(130, 193, 50, 7, 0xFF7A5233);
        if (stage <= 0) a.oval(130, 189, 8, 6, 0xFFD9A45A);
        else if (stage == 1) {
            a.line(0xFF3D8B5F, 4);
            c.drawLine(130, 192, 130, 168, a.p);
            a.oval(117, 166, 13, 6, 0xFF3D8B5F);
            a.oval(143, 166, 13, 6, 0xFF6DB07A);
        } else {
            float s = fit * (stage == 2 ? .72f : 1);
            c.save();
            c.translate(130, 194);
            c.scale(s, s);
            a.line(0xFF7A5636, 7);
            if (shape != MAT) {
                c.drawLine(0, 0, 0, shape == BUSH ? -22 : -58, a.p);
                if (shape == OPEN || shape == WIDE) { c.drawLine(0, -40, -32, -64, a.p); c.drawLine(0, -42, 30, -60, a.p); c.drawLine(0, -50, -8, -88, a.p); c.drawLine(0, -46, 22, -84, a.p); }
            }
            for (float[] e : shape) {
                a.oval(e[0], e[1], e[2], e[3], resting ? 0xFF5F8468 : 0xFF2F7047);
                a.oval(e[0] - e[2] * .1, e[1] - e[3] * .22, e[2] * .8, e[3] * .66, resting ? 0xFF7FA085 : 0xFF4E9560);
            }
            if (stage >= 3) for (int i = 0; i < 12; i++) {
                float[] e = shape[(i * 2 + 1) % shape.length];
                double t = i / shape.length * 2.399 + i % shape.length * 1.7 + 1, r = Math.sqrt(((i * 7) % 11 + 1.5) / 12.5) * .9;
                a.oval(e[0] + Math.cos(t) * e[2] * r, e[1] + Math.sin(t) * e[3] * r, 5, 5, flower);
            }
            c.restore();
        }
        a.line(0xFFF2FBF6, 3.6f);
        c.drawPath(dome, a.p);
        a.line(0xBFFFFFFF, 6);
        c.drawLine(72, 172, 72, 112, a.p);
        a.round(118, 24, 24, 10, 3, BS);
        a.round(46, 202, 168, 11, 4, BS);
        a.round(34, 212, 192, 68, 8, TD);
        a.round(37, 215, 186, 62, 6, TK);
        a.round(74, 224, 112, 44, 8, 0xFF0F2D28);
        a.line(resting ? 0xFFA7B9A2 : 0xFFF0C64C, 5);
        for (int i = 0; i < 4; i++) { a.p.setAlpha(i <= stage && !resting ? 255 : 70); c.drawPoint(100 + i * 20, 246, a.p); }
        a.p.setAlpha(255);
        a.oval(54, 247, 9, 9, BS);
        a.round(198, 232, 16, 6, 3, 0xFFB5492C);
        a.round(198, 246, 16, 6, 3, OC);
        return b;
    }
}
