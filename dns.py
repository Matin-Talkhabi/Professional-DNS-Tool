import subprocess
import time
from operator import itemgetter

class color:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

# DNS servers with real names
dns_options = {
    "1": ("Asiatech DNS", "178.22.122.100"),
    "2": ("ParsOnline DNS", "185.51.200.2"),
    "3": ("Shatel DNS", "185.55.84.100"),
    "4": ("Afranet DNS", "178.22.122.250"),
    "5": ("Electro DNS", "46.32.123.4"),
    "6": ("Shecan / Shakdan DNS", "178.22.122.115"),
    "7": ("Google DNS", "8.8.8.8"),
    "8": ("Cloudflare DNS", "1.1.1.1")
}

INTERFACE_NAME = "Ethernet"

def get_current_dns(interface):
    try:
        output = subprocess.check_output(
            f'netsh interface ipv4 show dnsservers name="{interface}"',
            shell=True, text=True, encoding="utf-8"
        )
        return output
    except subprocess.CalledProcessError:
        return "Unable to fetch current DNS."

def set_dns(interface, preferred_dns, alternate_dns=None):
    print(f"{color.OKGREEN}🌐 Applying Preferred DNS: {preferred_dns}{color.ENDC}")
    subprocess.run(f'netsh interface ipv4 set dnsservers name="{interface}" static {preferred_dns} primary', shell=True)
    if alternate_dns:
        print(f"{color.OKGREEN}🌐 Applying Alternate DNS: {alternate_dns}{color.ENDC}")
        subprocess.run(f'netsh interface ipv4 add dnsservers name="{interface}" {alternate_dns} index=2', shell=True)
    print(f"{color.OKGREEN}✅ DNS applied successfully!{color.ENDC}")

def clear_dns(interface):
    subprocess.run(f'netsh interface ipv4 set dnsservers name="{interface}" dhcp', shell=True)
    print(f"{color.OKCYAN}♻️ DNS cleared (automatic){color.ENDC}")

def ping_dns(dns):
    try:
        output = subprocess.check_output(f'ping -n 2 {dns}', shell=True, text=True)
        for line in output.splitlines():
            if "Average" in line:
                avg_time = line.split("Average = ")[1]
                return int(avg_time.replace("ms","").strip())
        return None
    except subprocess.CalledProcessError:
        return None

def check_dns_speed(exclude_ip=None):
    results = []
    for key, (name, ip) in dns_options.items():
        if ip == exclude_ip:
            continue
        avg = ping_dns(ip)
        if avg is not None:
            results.append((name, ip, avg))
        else:
            results.append((name, ip, float('inf')))
    results.sort(key=itemgetter(2))
    return results

def show_menu():
    print(f"\n{color.HEADER}===== Professional DNS Tool ====={color.ENDC}")
    print(f"{color.OKCYAN}Current DNS Servers:{color.ENDC}")
    print(get_current_dns(INTERFACE_NAME))
    print("\nOptions:")
    for key, (name, ip) in dns_options.items():
        print(f"{key}. {name} ({ip})")
    print("a. Apply all DNS")
    print("c. Clear DNS (automatic)")
    print("s. Speed test DNS and rank")
    print("b. Apply Best DNS based on speed")
    print("q. Quit")
    choice = input("\nEnter your choice: ").lower()
    return choice

def main():
    best_dns_cache = []
    while True:
        choice = show_menu()
        if choice in dns_options:
            selected_ip = dns_options[choice][1]
            # پیدا کردن سریع‌ترین DNS دیگر برای Alternate
            other_dns = check_dns_speed(exclude_ip=selected_ip)
            alternate_ip = other_dns[0][1] if other_dns else None
            set_dns(INTERFACE_NAME, selected_ip, alternate_ip)
        elif choice == "a":
            all_ips = [dns for name, dns in dns_options.values()]
            set_dns(INTERFACE_NAME, all_ips[0], all_ips[1] if len(all_ips)>1 else None)
        elif choice == "c":
            clear_dns(INTERFACE_NAME)
        elif choice == "s":
            results = check_dns_speed()
            print(f"\n{color.BOLD}🏆 DNS Speed Ranking:{color.ENDC}")
            for rank, (name, ip, ping_time) in enumerate(results, start=1):
                display_ping = f"{ping_time} ms" if ping_time != float('inf') else "N/A"
                print(f"{rank}. {name} ({ip}) → {display_ping}")
        elif choice == "b":
            if not best_dns_cache:
                best_dns_cache = check_dns_speed()
            fastest_dns_ip = best_dns_cache[0][1]
            other_dns = best_dns_cache[1][1] if len(best_dns_cache)>1 else None
            set_dns(INTERFACE_NAME, fastest_dns_ip, other_dns)
        elif choice == "q":
            print(f"{color.BOLD}👋 Exiting...{color.ENDC}")
            break
        else:
            print(f"{color.WARNING}⚠️ Invalid choice, try again!{color.ENDC}")

if __name__ == "__main__":
    main()
