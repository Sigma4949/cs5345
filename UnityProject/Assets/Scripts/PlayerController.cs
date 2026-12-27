using UnityEngine;
using UnityEngine.UI;

// FPS-игрок: WASD/бег/присед/прыжок, мышь, стрельба рейкастом, AK-47 / USP-S / AWP, магазин на B.
public class PlayerController : MonoBehaviour
{
    public Transform cam; public GameManager gm; public Text hudBottom;
    CharacterController cc; float yaw, pitch, velY; bool locked;
    public float hp = 100, armor = 100; public bool alive = true;

    class W { public string name; public float dmg, head, rate; public int mag; public bool auto; }
    readonly W[] weapons = {
        new W{name="AK-47", dmg=36, head=4,   rate=0.10f, mag=30, auto=true},
        new W{name="USP-S", dmg=24, head=3.2f,rate=0.26f, mag=12, auto=false},
        new W{name="AWP",   dmg=110,head=2,   rate=1.45f, mag=5,  auto=false},
    };
    int cur; int[] ammo = {30,12,5}, reserve = {90,48,20}; float lastShot; bool reloading;
    public GameObject[] weaponModels; float plantHold;

    void Start()
    {
        cc = GetComponent<CharacterController>();
        Cursor.lockState = CursorLockMode.Locked; locked = true;
        UpdateHUD();
    }

    void Update()
    {
        if (Input.GetKeyDown(KeyCode.Escape)) { Cursor.lockState = CursorLockMode.None; locked = false; }
        if (Input.GetMouseButtonDown(0) && !locked) { Cursor.lockState = CursorLockMode.Locked; locked = true; }
        if (!locked || !alive) return;

        yaw += Input.GetAxis("Mouse X") * 2.1f; pitch = Mathf.Clamp(pitch - Input.GetAxis("Mouse Y") * 2.1f, -85, 85);
        transform.rotation = Quaternion.Euler(0, yaw, 0); cam.localRotation = Quaternion.Euler(pitch, 0, 0);

        float speed = Input.GetKey(KeyCode.LeftShift) ? 8.2f : (Input.GetKey(KeyCode.LeftControl) ? 3f : 5.2f);
        var move = (transform.forward * Input.GetAxisRaw("Vertical") + transform.right * Input.GetAxisRaw("Horizontal")).normalized * speed;
        if (cc.isGrounded) { velY = -1; if (Input.GetKeyDown(KeyCode.Space)) velY = 7.5f; } else velY -= 22 * Time.deltaTime;
        move.y = velY; cc.Move(move * Time.deltaTime);

        if (Input.GetKeyDown(KeyCode.Alpha1)) { cur = 0; SwitchViewmodel(); UpdateHUD(); }
        if (Input.GetKeyDown(KeyCode.Alpha2)) { cur = 1; SwitchViewmodel(); UpdateHUD(); }
        if (Input.GetKeyDown(KeyCode.R)) Reload();
        if (Input.GetKeyDown(KeyCode.B) && gm.money >= 4750) { gm.money -= 4750; cur = 2; SwitchViewmodel(); ammo[2] = 5; Debug.Log("Куплена AWP"); UpdateHUD(); }
        if (weapons[cur].auto ? Input.GetMouseButton(0) : Input.GetMouseButtonDown(0)) Shoot();
        // C4: держи E рядом с A-плентом 3 секунды
        bool nearPlant = Vector3.Distance(transform.position, gm.plantZone) < 6f;
        if (nearPlant && !gm.bombPlanted)
        {
            if (Input.GetKey(KeyCode.E)) { plantHold += Time.deltaTime; if (gm.hudCenter) gm.hudCenter.text = $"УСТАНОВКА БОМБЫ... {Mathf.CeilToInt(plantHold)}/3"; if (plantHold >= 3f) { gm.PlantBomb(); plantHold = 0; } }
            else { plantHold = 0; if (gm.hudCenter && gm.bombTimer <= 0) gm.hudCenter.text = "Держи E — установить бомбу (A-плент)"; }
        } else plantHold = 0;
    }

    void Shoot()
    {
        var w = weapons[cur];
        if (reloading || Time.time - lastShot < w.rate) return;
        if (ammo[cur] <= 0) { Reload(); return; }
        lastShot = Time.time; ammo[cur]--; pitch -= w.rate * 8f; SoundManager.Shot(); // отдача + звук
        var ray = new Ray(cam.position, cam.forward);
        if (Physics.Raycast(ray, out var hit, 250))
        {
            var bot = hit.collider.GetComponentInParent<BotAI>();
            if (bot && bot.alive)
            {
                bool head = hit.point.y > bot.transform.position.y + 0.7f;
                SoundManager.Hit(head); bot.TakeDamage(w.dmg * (head ? w.head : 1), head);
            }
            Debug.DrawLine(ray.origin, hit.point, Color.yellow, 0.05f);
        }
        UpdateHUD();
    }

    void SwitchViewmodel() { if (weaponModels == null) return; for (int i = 0; i < weaponModels.Length; i++) if (weaponModels[i]) weaponModels[i].SetActive(i == cur); }
    void Reload()
    {
        var w = weapons[cur]; if (reloading || ammo[cur] == w.mag || reserve[cur] <= 0) return;
        reloading = true; Invoke(nameof(FinishReload), 1.1f);
    }
    void FinishReload()
    {
        int take = Mathf.Min(weapons[cur].mag - ammo[cur], reserve[cur]);
        ammo[cur] += take; reserve[cur] -= take; reloading = false; UpdateHUD();
    }

    public void TakeDamage(float d)
    {
        if (!alive) return;
        float absorbed = Mathf.Min(armor, d * 0.6f); armor -= absorbed; hp -= d - absorbed;
        if (hp <= 0) { hp = 0; alive = false; gm.OnPlayerKilled(); }
        UpdateHUD();
    }

    public void ResetPlayer(Vector3 pos)
    {
        cc.enabled = false; transform.position = pos; cc.enabled = true;
        hp = 100; armor = Mathf.Max(armor, 50); alive = true; UpdateHUD();
    }

    void UpdateHUD()
    {
        if (hudBottom) hudBottom.text = $"HP {Mathf.CeilToInt(hp)}   БРОНЯ {Mathf.CeilToInt(armor)}        {weapons[cur].name}   {ammo[cur]} / {reserve[cur]}";
    }
}
