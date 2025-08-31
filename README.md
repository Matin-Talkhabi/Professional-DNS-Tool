# Professional DNS Tool

A powerful and user-friendly DNS management tool for Windows that allows you to easily switch between different DNS servers, test their performance, and automatically apply the fastest DNS for your network.

## 🌟 Features

- **Multiple DNS Servers**: Pre-configured with popular Iranian and international DNS servers
- **Smart DNS Testing**: Uses both `nslookup` and `ping` methods for accurate performance measurement
- **Automatic Interface Detection**: Automatically detects and manages your network interfaces
- **Performance Ranking**: Ranks DNS servers by speed to help you choose the best one
- **Easy DNS Switching**: One-click DNS server switching with automatic fallback DNS
- **Colorful Interface**: Beautiful colored terminal interface with emojis for better user experience
- **Error Handling**: Robust error handling with informative messages

## 🚀 Supported DNS Servers

| # | Name | IP Address | Type |
|---|------|------------|------|
| 1 | Asiatech DNS | 178.22.122.100 | Iranian |
| 2 | ParsOnline DNS | 185.51.200.2 | Iranian |
| 3 | Shatel DNS | 185.55.84.100 | Iranian |
| 4 | Afranet DNS | 178.22.122.250 | Iranian |
| 5 | Electro DNS | 46.32.123.4 | Iranian |
| 6 | Shecan / Shakdan DNS | 178.22.122.115 | Iranian |
| 7 | Google DNS | 8.8.8.8 | International |
| 8 | Cloudflare DNS | 1.1.1.1 | International |

## 📋 Requirements

- Windows 10/11
- Python 3.7 or higher
- Administrator privileges (required for DNS changes)
- Active internet connection

## 🛠️ Installation

1. **Clone or download** this repository to your local machine
2. **Navigate** to the project directory:
   ```bash
   cd dns
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the tool** (as Administrator):
   ```bash
   python dns.py
   ```

## 🎯 Usage

### Main Menu Options

- **1-8**: Select and apply a specific DNS server
- **a**: Apply all DNS servers (first as primary, second as alternate)
- **c**: Clear DNS settings (return to automatic DHCP)
- **s**: Speed test DNS servers using nslookup (recommended for DNS performance)
- **p**: Speed test DNS servers using ping (network latency)
- **b**: Apply the fastest DNS server automatically
- **i**: Change network interface
- **q**: Quit the application

### DNS Testing Methods

#### Nslookup Method (Option 's')
- More accurate for DNS resolution performance
- Tests actual DNS query response time
- Recommended for choosing the best DNS server

#### Ping Method (Option 'p')
- Tests network latency to DNS servers
- Useful for network troubleshooting
- Shows raw network performance

### Automatic DNS Selection

The tool automatically:
- Detects your network interfaces
- Tests all DNS servers for performance
- Applies the fastest DNS as primary
- Sets the second fastest as alternate DNS

## 🔧 Technical Details

- **Interface Detection**: Automatically detects enabled network interfaces
- **Error Handling**: Comprehensive error handling for network operations
- **Performance Optimization**: Efficient DNS testing with timeout management
- **Cross-Platform**: Designed for Windows (uses `netsh` commands)

## ⚠️ Important Notes

- **Administrator Rights**: This tool requires administrator privileges to modify DNS settings
- **Network Interface**: The tool automatically detects your active network interface
- **DNS Changes**: DNS changes take effect immediately but may require a few seconds to propagate
- **Backup**: Consider noting your current DNS settings before making changes

## 🐛 Troubleshooting

### Common Issues

1. **"Access Denied" Error**
   - Run the tool as Administrator
   - Right-click on PowerShell/Command Prompt and select "Run as Administrator"

2. **DNS Not Working**
   - Check your internet connection
   - Try clearing DNS cache: `ipconfig /flushdns`
   - Use option 'c' to return to automatic DNS

3. **Interface Not Found**
   - Ensure your network adapter is enabled
   - Check if you're connected to a network

### Performance Tips

- Use option 's' (nslookup) for more accurate DNS performance testing
- Test during different times of day for consistent results
- Consider your geographic location when choosing DNS servers

## 🤝 Contributing

Feel free to contribute to this project by:
- Reporting bugs
- Suggesting new features
- Adding more DNS servers
- Improving the code

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Iranian ISPs for providing reliable DNS services
- Open source community for inspiration and tools
- Windows networking tools and documentation

---

**Made with ❤️ for better internet experience in Iran** 