using System.Collections.Generic;
using UnityEngine;

/// <summary>Small runtime-painted pixel icons for the v2 skill/upgrade catalog.</summary>
public static class CatalogIcons
{
    const int S = 32;
    static readonly Dictionary<string, Texture2D> cache = new Dictionary<string, Texture2D>();

    static readonly Color32 Transparent = new Color32(0, 0, 0, 0);
    static readonly Color32 Gold = new Color32(247, 205, 111, 255);
    static readonly Color32 Bright = new Color32(255, 239, 184, 255);
    static readonly Color32 Cream = new Color32(236, 221, 184, 255);
    static readonly Color32 Rust = new Color32(177, 98, 50, 255);
    static readonly Color32 Brown = new Color32(106, 65, 38, 255);
    static readonly Color32 Dark = new Color32(52, 37, 26, 255);
    static readonly Color32 Ink = new Color32(47, 34, 24, 255);
    static readonly Color32 Steel = new Color32(177, 192, 192, 255);
    static readonly Color32 SteelLight = new Color32(230, 236, 223, 255);
    static readonly Color32 Orange = new Color32(238, 140, 55, 255);
    static readonly Color32 Red = new Color32(181, 70, 54, 255);
    static readonly Color32 Green = new Color32(131, 166, 92, 255);

    public static Texture2D Get(string key)
    {
        if (string.IsNullOrEmpty(key)) key = "wood";
        if (cache.TryGetValue(key, out var tex) && tex != null) return tex;
        tex = Build(key);
        cache[key] = tex;
        return tex;
    }

    static Texture2D Build(string key)
    {
        var t = new Texture2D(S, S, TextureFormat.RGBA32, false);
        t.name = "Icon_" + key;
        t.filterMode = FilterMode.Point;
        t.wrapMode = TextureWrapMode.Clamp;
        var px = new Color32[S * S];
        for (int i = 0; i < px.Length; i++) px[i] = Transparent;

        switch (key)
        {
            case "axe":
                FillRect(px, 11, 8, 4, 20, Brown);
                FillRect(px, 12, 9, 2, 17, Rust);
                FillRect(px, 15, 5, 11, 4, Steel);
                FillRect(px, 17, 9, 9, 3, Steel);
                FillRect(px, 23, 12, 3, 5, Steel);
                FillRect(px, 15, 5, 10, 1, SteelLight);
                FillRect(px, 19, 9, 6, 1, SteelLight);
                break;
            case "hammer":
                FillRect(px, 13, 10, 5, 18, Brown);
                FillRect(px, 14, 11, 2, 15, Rust);
                FillRect(px, 7, 6, 18, 7, Steel);
                FillRect(px, 8, 7, 16, 2, SteelLight);
                FillRect(px, 10, 11, 12, 1, Dark);
                break;
            case "star":
                Spark(px, 16, 16, 13, Gold);
                Spark(px, 16, 16, 9, Bright);
                FillRect(px, 15, 3, 2, 26, Gold);
                FillRect(px, 3, 15, 26, 2, Gold);
                FillRect(px, 15, 7, 2, 18, Bright);
                FillRect(px, 7, 15, 18, 2, Bright);
                break;
            case "coin":
                Circle(px, 16, 16, 12, Gold);
                Circle(px, 16, 16, 9, Rust);
                Circle(px, 16, 16, 7, Bright);
                FillRect(px, 15, 10, 2, 12, Gold);
                FillRect(px, 12, 12, 8, 2, Gold);
                FillRect(px, 12, 18, 8, 2, Gold);
                break;
            case "clock":
                Circle(px, 16, 16, 12, Gold);
                Circle(px, 16, 16, 9, Dark);
                Circle(px, 16, 16, 8, Cream);
                FillRect(px, 15, 8, 2, 9, Ink);
                FillRect(px, 16, 15, 7, 2, Ink);
                FillRect(px, 8, 4, 3, 4, Gold);
                FillRect(px, 21, 4, 3, 4, Gold);
                break;
            case "helper":
                Circle(px, 16, 9, 5, Cream);
                FillRect(px, 12, 14, 8, 4, Cream);
                FillRect(px, 8, 18, 16, 4, Rust);
                FillRect(px, 5, 21, 22, 6, Brown);
                FillRect(px, 11, 15, 10, 2, Gold);
                FillRect(px, 14, 20, 4, 5, Gold);
                break;
            case "scroll":
                FillRect(px, 6, 6, 20, 21, Cream);
                FillRect(px, 4, 5, 24, 4, Brown);
                FillRect(px, 4, 24, 24, 4, Brown);
                FillRect(px, 9, 11, 14, 2, Rust);
                FillRect(px, 9, 15, 14, 2, Rust);
                FillRect(px, 9, 19, 9, 2, Rust);
                FillRect(px, 6, 6, 20, 1, Bright);
                break;
            case "contract":
                FillRect(px, 7, 4, 18, 24, Cream);
                FillRect(px, 21, 4, 4, 4, Gold);
                FillRect(px, 10, 10, 11, 2, Ink);
                FillRect(px, 10, 14, 11, 2, Ink);
                FillRect(px, 10, 18, 7, 2, Ink);
                Circle(px, 21, 23, 4, Red);
                Circle(px, 21, 23, 2, Bright);
                break;
            case "wood":
                Circle(px, 16, 16, 12, Dark);
                Circle(px, 16, 16, 10, Rust);
                Circle(px, 16, 16, 7, Cream);
                Circle(px, 16, 16, 5, Gold);
                Circle(px, 16, 16, 2, Rust);
                FillRect(px, 8, 6, 8, 3, Green);
                break;
            case "bolt":
                FillRect(px, 18, 3, 6, 9, Bright);
                FillRect(px, 12, 11, 8, 8, Gold);
                FillRect(px, 8, 18, 12, 4, Bright);
                FillRect(px, 10, 21, 5, 8, Gold);
                FillRect(px, 19, 3, 3, 8, Bright);
                break;
            case "flame":
                FillRect(px, 14, 4, 5, 13, Orange);
                FillRect(px, 11, 11, 10, 10, Orange);
                FillRect(px, 8, 16, 16, 10, Red);
                Circle(px, 16, 22, 7, Orange);
                FillRect(px, 14, 15, 4, 10, Bright);
                Circle(px, 16, 25, 3, Bright);
                break;
            case "crown":
                FillRect(px, 6, 23, 20, 5, Gold);
                FillRect(px, 5, 10, 4, 14, Gold);
                FillRect(px, 14, 6, 4, 17, Gold);
                FillRect(px, 23, 10, 4, 14, Gold);
                FillRect(px, 9, 15, 5, 9, Bright);
                FillRect(px, 18, 15, 5, 9, Bright);
                FillRect(px, 8, 24, 16, 2, Rust);
                break;
            case "lock":
                FillRect(px, 9, 13, 14, 13, Gold);
                FillRect(px, 12, 7, 3, 8, Gold);
                FillRect(px, 17, 7, 3, 8, Gold);
                FillRect(px, 12, 6, 8, 3, Gold);
                FillRect(px, 15, 17, 3, 5, Dark);
                break;
            default:
                Circle(px, 16, 16, 10, Gold);
                FillRect(px, 11, 11, 10, 10, Cream);
                break;
        }
        t.SetPixels32(px);
        t.Apply(false, true);
        return t;
    }

    static void Put(Color32[] p, int x, int y, Color32 c)
    {
        if (x < 0 || x >= S || y < 0 || y >= S || c.a == 0) return;
        p[y * S + x] = c;
    }

    static void FillRect(Color32[] p, int x, int y, int w, int h, Color32 c)
    {
        for (int yy = y; yy < y + h; yy++)
            for (int xx = x; xx < x + w; xx++) Put(p, xx, yy, c);
    }

    static void Circle(Color32[] p, int cx, int cy, int r, Color32 c)
    {
        int r2 = r * r;
        for (int y = cy - r; y <= cy + r; y++)
            for (int x = cx - r; x <= cx + r; x++)
                if ((x - cx) * (x - cx) + (y - cy) * (y - cy) <= r2) Put(p, x, y, c);
    }

    static void Spark(Color32[] p, int cx, int cy, int r, Color32 c)
    {
        for (int d = -r; d <= r; d++)
        {
            int half = (r - Mathf.Abs(d)) / 2;
            for (int x = cx - half; x <= cx + half; x++)
            {
                Put(p, x, cy + d, c);
                Put(p, x, cy + 1 + d, c);
            }
        }
    }
}
