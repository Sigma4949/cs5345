using UnityEngine;

// Бот T-стороны: бродит по карте, при виде игрока преследует и стреляет.
public class BotAI : MonoBehaviour
{
    public Transform player; public GameManager gm; public PlayerController pc;
    public float hp = 100; public bool alive = true;
    CharacterController cc; Vector3 target; float shootCd = 1, speed = 3;
    Vector3 spawn;

    void Start() { cc = GetComponent<CharacterController>(); spawn = transform.position; NewTarget(); }

    void Update()
    {
        if (!alive || pc == null || !pc.alive) return;
        float dist = Vector3.Distance(transform.position, player.position);
        Vector3 dest = (dist < 38 || (gm && gm.bombPlanted)) ? player.position : target;
        if (dist >= 38 && Vector3.Distance(transform.position, target) < 2) NewTarget();
        var dir = dest - transform.position; dir.y = 0;
        if (dir.magnitude > (dist < 38 ? 7 : 0.5f))
        {
            dir.Normalize(); cc.Move(dir * speed * Time.deltaTime + Physics.gravity * Time.deltaTime);
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(dir), 8 * Time.deltaTime);
        }
        if (dist < 42)
        {
            shootCd -= Time.deltaTime;
            if (shootCd <= 0)
            {
                shootCd = 0.7f + Random.value * 1.1f;
                if (Random.value < Mathf.Max(0.12f, 0.55f - dist * 0.008f)) pc.TakeDamage(6 + Random.value * 13);
            }
        }
    }

    void NewTarget() { target = new Vector3(Random.Range(-50, 50), transform.position.y, Random.Range(-50, 50)); }

    public void TakeDamage(float dmg, bool head)
    {
        if (!alive) return;
        hp -= dmg; Debug.Log(head ? "HEADSHOT!" : "Попадание");
        if (hp <= 0) { alive = false; transform.rotation = Quaternion.Euler(-90, 0, 0); gm.OnBotKilled(this); Invoke(nameof(Respawn), 3.5f); }
    }

    public void Respawn()
    {
        hp = 100; alive = true; transform.rotation = Quaternion.identity;
        if (cc) { cc.enabled = false; transform.position = spawn; cc.enabled = true; } else transform.position = spawn;
    }
}
