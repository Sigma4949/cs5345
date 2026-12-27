using UnityEngine;
using UnityEngine.UI;

// STRIKE ARENA 2 (Unity) - вся карта, свет, игрок, боты и HUD строятся кодом.
// Сцена нужна одна и пустая: повесь этот скрипт на пустой GameObject (или Strike Arena -> Создать сцену).
public class Bootstrap : MonoBehaviour
{
    static Material Mat(Color c, float rough = 0.9f)
    {
        var m = new Material(Shader.Find("Standard"));
        m.color = c; m.roughness = rough; return m;
    }

    void Awake()
    {
        // --- свет и небо ---
        RenderSettings.ambientLight = new Color(0.55f, 0.6f, 0.65f);
        RenderSettings.fog = true; RenderSettings.fogColor = new Color(0.72f, 0.66f, 0.55f);
        RenderSettings.fogStartDistance = 55; RenderSettings.fogEndDistance = 180;
        var sunGo = new GameObject("Sun");
        var sun = sunGo.AddComponent<Light>();
        sun.type = LightType.Directional; sun.intensity = 1.6f;
        sun.color = new Color(1f, 0.89f, 0.7f); sun.shadows = LightShadows.Soft;
        sunGo.transform.rotation = Quaternion.Euler(50, 30, 0);

        var wall = Mat(new Color(0.73f, 0.6f, 0.41f));
        var wall2 = Mat(new Color(0.62f, 0.52f, 0.38f));
        var stone = Mat(new Color(0.56f, 0.54f, 0.5f));
        var crate = Mat(new Color(0.54f, 0.42f, 0.24f), 0.85f);
        var dark = Mat(new Color(0.14f, 0.16f, 0.18f), 0.5f);

        // --- земля ---
        var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
        ground.name = "Ground"; ground.transform.localScale = new Vector3(22, 1, 22);
        ground.GetComponent<Renderer>().material = Mat(new Color(0.76f, 0.63f, 0.42f), 1f);
        ground.isStatic = true;

        // --- карта в стиле Dust (стены = кубы с коллайдерами) ---
        Box(0, 3.5f, -62, 124, 7, 2, wall2); Box(0, 3.5f, 62, 124, 7, 2, wall2);
        Box(-62, 3.5f, 0, 2, 7, 124, wall2); Box(62, 3.5f, 0, 2, 7, 124, wall2);
        Box(-34, 2.5f, -34, 22, 5, 2, wall); Box(-45, 2.5f, -23, 2, 5, 22, wall);
        Box(-24, 1.6f, -42, 14, 3.2f, 8, stone);
        Box(-38, 1.5f, -36, 3, 3, 3, crate); Box(-34.5f, 1.5f, -36, 3, 3, 3, crate); Box(-36, 4.5f, -36, 3, 3, 3, crate);
        Box(0, 2, -10, 34, 4, 2, wall); Box(-8, 2, 8, 2, 4, 34, wall2);
        Box(14, 2.5f, -28, 2, 5, 42, wall); Box(8, 1.5f, 18, 26, 3, 2, wall);
        Box(36, 2.5f, 34, 28, 5, 2, wall); Box(36, 2.5f, 50, 28, 5, 2, wall);
        Box(38, 2.5f, -36, 20, 5, 2, wall); Box(48, 2.5f, -25, 2, 5, 22, wall);
        Box(40, 1.5f, -34, 3, 3, 3, crate); Box(43, 1.5f, -34, 3, 3, 3, crate);
        foreach (var p in new[] { new Vector2(-10, -40), new Vector2(18, 34), new Vector2(-28, 20), new Vector2(4, -46), new Vector2(-48, 8), new Vector2(24, -6), new Vector2(-16, 44), new Vector2(52, 12) })
            Box(p.x, 1.2f, p.y, 3, 2.4f, 3, crate);

        // --- менеджер игры ---
        var gm = new GameObject("GameManager").AddComponent<GameManager>();

        // --- игрок ---
        var player = new GameObject("Player");
        player.transform.position = new Vector3(48, 1.2f, 48);
        var cc = player.AddComponent<CharacterController>();
        cc.height = 1.8f; cc.radius = 0.35f; cc.center = new Vector3(0, 0.9f, 0);
        var camGo = new GameObject("Camera");
        camGo.transform.SetParent(player.transform); camGo.transform.localPosition = new Vector3(0, 1.65f, 0);
        var cam = camGo.AddComponent<Camera>(); cam.fieldOfView = 78; cam.tag = "MainCamera";
        camGo.AddComponent<AudioListener>();
        var pc = player.AddComponent<PlayerController>(); pc.cam = camGo.transform;
        // viewmodel-оружие: AK-47 / USP-S / AWP из примитивов
        pc.weaponModels = new[] {
            WeaponViewmodel.Build(0, camGo.transform),
            WeaponViewmodel.Build(1, camGo.transform),
            WeaponViewmodel.Build(2, camGo.transform),
        };
        pc.weaponModels[1].SetActive(false); pc.weaponModels[2].SetActive(false);
        // маркер A-плента для C4
        var zone = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
        zone.name = "PlantZoneA"; Destroy(zone.GetComponent<Collider>());
        zone.transform.position = new Vector3(-36, 0.06f, -36); zone.transform.localScale = new Vector3(10, 0.1f, 10);
        zone.GetComponent<Renderer>().material = Mat(new Color(0.9f, 0.65f, 0.1f), 0.7f);

        // --- боты ---
        var spawns = new[] { new Vector3(-40, 1, -40), new Vector3(-20, 1, -45), new Vector3(40, 1, -40), new Vector3(20, 1, 45), new Vector3(-45, 1, 20) };
        foreach (var s in spawns)
        {
            var bot = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            bot.name = "Bot_T"; bot.transform.position = s; bot.transform.localScale = new Vector3(0.8f, 1f, 0.8f);
            bot.GetComponent<Renderer>().material = Mat(new Color(0.42f, 0.29f, 0.21f));
            var bcc = bot.AddComponent<CharacterController>(); // коллайдер капсулы заменяем контроллером
            Destroy(bot.GetComponent<CapsuleCollider>());
            bcc.height = 1.8f; bcc.center = new Vector3(0, 0.1f, 0);
            var head = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            head.transform.SetParent(bot.transform); head.transform.localPosition = new Vector3(0, 0.85f, 0); head.transform.localScale = Vector3.one * 0.45f;
            head.GetComponent<Renderer>().material = Mat(new Color(0.85f, 0.65f, 0.49f), 0.7f);
            var ai = bot.AddComponent<BotAI>(); ai.player = player.transform; ai.gm = gm; ai.pc = pc;
            gm.bots.Add(ai);
        }
        gm.player = pc; pc.gm = gm;
        BuildHUD(gm, pc);
    }

    static void Box(float x, float y, float z, float sx, float sy, float sz, Material m)
    {
        var b = GameObject.CreatePrimitive(PrimitiveType.Cube);
        b.transform.position = new Vector3(x, y, z); b.transform.localScale = new Vector3(sx, sy, sz);
        b.GetComponent<Renderer>().material = m; b.isStatic = true;
    }

    static void BuildHUD(GameManager gm, PlayerController pc)
    {
        var canvasGo = new GameObject("HUD"); var canvas = canvasGo.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay; canvasGo.AddComponent<CanvasScaler>();
        Text Mk(string txt, Vector2 pos, int size)
        {
            var go = new GameObject("T"); go.transform.SetParent(canvasGo.transform);
            var t = go.AddComponent<Text>(); t.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            t.text = txt; t.fontSize = size; t.color = Color.white; t.alignment = TextAnchor.MiddleCenter;
            var rt = go.GetComponent<RectTransform>(); rt.sizeDelta = new Vector2(700, 70);
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f); rt.anchoredPosition = pos; return t;
        }
        gm.hudScore = Mk("CT 0 : 0 T", new Vector2(0, 330), 28);
        gm.hudBottom = Mk("", new Vector2(0, -330), 26);
        gm.hudCenter = Mk("", Vector2.zero, 34);
        Mk("+", Vector2.zero, 26);
        pc.hudBottom = gm.hudBottom;
    }
}
