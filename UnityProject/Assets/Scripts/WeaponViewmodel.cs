using UnityEngine;

// Модели оружия из примитивов: AK-47 / USP-S (с глушителем) / AWP (с прицелом и сошками).
public static class WeaponViewmodel
{
    static Material dark = new Material(Shader.Find("Standard")) { color = new Color(0.13f, 0.14f, 0.16f), roughness = 0.45f, metalness = 0.6f };
    static Material wood = new Material(Shader.Find("Standard")) { color = new Color(0.45f, 0.28f, 0.14f), roughness = 0.8f };
    static Material metal = new Material(Shader.Find("Standard")) { color = new Color(0.35f, 0.38f, 0.42f), roughness = 0.3f, metalness = 0.85f };

    static GameObject Part(Transform parent, Vector3 pos, Vector3 scale, Material m, string name = "part")
    {
        var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
        g.name = name; Object.Destroy(g.GetComponent<Collider>());
        g.transform.SetParent(parent); g.transform.localPosition = pos; g.transform.localScale = scale;
        g.GetComponent<Renderer>().material = m; return g;
    }

    public static GameObject Build(int index, Transform cam)
    {
        var root = new GameObject(index == 0 ? "AK-47" : index == 1 ? "USP-S" : "AWP");
        root.transform.SetParent(cam); root.transform.localPosition = new Vector3(0.28f, -0.24f, 0.55f);
        if (index == 0) // AK-47
        {
            Part(root.transform, Vector3.zero, new Vector3(0.11f, 0.15f, 0.6f), dark);
            Part(root.transform, new Vector3(0, 0.02f, 0.55f), new Vector3(0.06f, 0.08f, 0.5f), metal);
            Part(root.transform, new Vector3(0, -0.16f, 0.05f), new Vector3(0.08f, 0.24f, 0.14f), wood); // магазин
            Part(root.transform, new Vector3(0, -0.12f, -0.25f), new Vector3(0.09f, 0.2f, 0.1f), wood);   // рукоять
            Part(root.transform, new Vector3(0, 0.01f, -0.38f), new Vector3(0.1f, 0.13f, 0.22f), wood);  // приклад
            Part(root.transform, new Vector3(0, 0.12f, 0.25f), new Vector3(0.03f, 0.07f, 0.03f), metal); // мушка
        }
        else if (index == 1) // USP-S
        {
            root.transform.localPosition = new Vector3(0.22f, -0.2f, 0.4f);
            Part(root.transform, Vector3.zero, new Vector3(0.09f, 0.13f, 0.3f), dark);
            Part(root.transform, new Vector3(0, 0.03f, 0.32f), new Vector3(0.07f, 0.07f, 0.28f), metal); // глушитель
            Part(root.transform, new Vector3(0, -0.14f, -0.05f), new Vector3(0.08f, 0.18f, 0.11f), dark);
        }
        else // AWP
        {
            Part(root.transform, Vector3.zero, new Vector3(0.12f, 0.16f, 0.85f), new Material(Shader.Find("Standard")) { color = new Color(0.22f, 0.32f, 0.18f), roughness = 0.6f });
            Part(root.transform, new Vector3(0, 0.02f, 0.75f), new Vector3(0.05f, 0.06f, 0.6f), metal); // ствол
            var scope = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Object.Destroy(scope.GetComponent<Collider>()); scope.name = "Scope";
            scope.transform.SetParent(root.transform); scope.transform.localPosition = new Vector3(0, 0.17f, 0.05f);
            scope.transform.localRotation = Quaternion.Euler(90, 0, 0); scope.transform.localScale = new Vector3(0.07f, 0.25f, 0.07f);
            scope.GetComponent<Renderer>().material = dark;
            Part(root.transform, new Vector3(0, -0.18f, 0.55f), new Vector3(0.03f, 0.18f, 0.03f), metal); // сошка L
            Part(root.transform, new Vector3(0.06f, -0.18f, 0.55f), new Vector3(0.03f, 0.18f, 0.03f), metal);
            Part(root.transform, new Vector3(0, -0.13f, 0.0f), new Vector3(0.08f, 0.2f, 0.12f), dark); // магазин
        }
        return root;
    }
}
