using UnityEngine;

// Все звуки синтезируются кодом (AudioClip.Create) — внешние файлы не нужны.
public static class SoundManager
{
    static AudioSource src;
    static AudioClip shotClip, hitClip, beepClip, boomClip, plantClip;

    static void Ensure()
    {
        if (src) return;
        var go = new GameObject("SoundManager");
        src = go.AddComponent<AudioSource>();
        shotClip = NoiseBurst(0.15f, 1800f);
        hitClip = Beep(700f, 0.08f, 0.25f);
        beepClip = Beep(1200f, 0.07f, 0.3f);
        plantClip = Beep(500f, 0.25f, 0.25f);
        boomClip = NoiseBurst(1.2f, 300f);
    }

    static AudioClip NoiseBurst(float dur, float cutoff)
    {
        int n = (int)(44100 * dur);
        var clip = AudioClip.Create("noise", n, 1, 44100, false);
        var data = new float[n]; float lp = 0;
        float a = Mathf.Clamp01(cutoff / 44100f);
        for (int i = 0; i < n; i++)
        {
            float env = Mathf.Pow(1f - (float)i / n, 2f);
            lp += a * ((Random.value * 2 - 1) - lp);
            data[i] = lp * env;
        }
        clip.SetData(data, 0); return clip;
    }

    static AudioClip Beep(float freq, float dur, float vol)
    {
        int n = (int)(44100 * dur);
        var clip = AudioClip.Create("beep", n, 1, 44100, false);
        var data = new float[n];
        for (int i = 0; i < n; i++) data[i] = Mathf.Sin(2 * Mathf.PI * freq * i / 44100f) * vol * (1f - (float)i / n);
        clip.SetData(data, 0); return clip;
    }

    public static void Shot() { Ensure(); src.PlayOneShot(shotClip, 0.6f); }
    public static void Hit(bool head) { Ensure(); src.PlayOneShot(hitClip, head ? 1f : 0.6f); }
    public static void BeepTick() { Ensure(); src.PlayOneShot(beepClip, 0.5f); }
    public static void Plant() { Ensure(); src.PlayOneShot(plantClip, 0.8f); }
    public static void Explosion() { Ensure(); src.PlayOneShot(boomClip, 1f); }
}
