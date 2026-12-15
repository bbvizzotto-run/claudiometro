# Claudiômetro (Claude-O-Meter)

Monitor USB de limites do Claude Code para ESP32-2432S028R (Cheap Yellow Display). Versão inicial 0.1. Adaptado do [Codex-O-Meter v0.6.1](https://github.com/bbvizzotto-run/codex-o-meter), de Bruno B. Vizzotto. Projeto independente, licença MIT.

Exibe a porcentagem disponível nas janelas de cinco horas e sete dias, contagem regressiva de renovação, barras animadas e indicador USB. Usa a [StatusLine oficial](https://code.claude.com/docs/en/statusline), sem enviar prompts extras ou acessar credenciais OAuth. Os dados são coletados durante o uso normal do Claude Code; não há consulta independente quando o Claude está ocioso.

## Instalação no Windows

```powershell
git clone https://github.com/bbvizzotto-run/claudiometro.git
cd claudiometro
python -m pip install -r requirements.txt
python monitor.py --install
```

O instalador preserva as outras configurações e não substitui uma StatusLine existente. Nesse caso, integre manualmente a chamada indicada, passando o mesmo JSON de stdin aos dois scripts. Reinicie Claude Code e utilize-o normalmente. Após uma resposta:

```powershell
python monitor.py --once
python monitor.py --list
python monitor.py --port COM3 --demo
```

Encerre o demo com Ctrl+C e execute `python monitor.py --port COM3` para dados reais. Substitua COM3 pela porta correta e feche o Arduino Serial Monitor. Também é possível usar `iniciar.bat COM3`.

## Firmware

O protocolo serial é compatível com o Codex-O-Meter (115200 baud, JSON por linha), portanto o teste inicial pode ser feito sem regravar. O firmware original mantém valores antigos visíveis em caso de erro; o novo firmware limpa esses valores.

1. Instale o suporte ESP32 no Arduino IDE, TFT_eSPI e ArduinoJson 7.
2. Faça backup do User_Setup.h da biblioteca TFT_eSPI e substitua pelo arquivo em tft-espi/User_Setup.h. Confira User_Setup_Select.h.
3. Abra ClaudeMeter/ClaudeMeter.ino, selecione ESP32 Dev Module e a porta COM correta.
4. Feche o monitor Python e grave a 115200 baud.

O firmware mantém a rotação, gamma, cores, pinagem e animações do original. A configuração ILI9341_2 é específica à variante CYD utilizada no projeto original.

## Dados e privacidade

Cache local apenas dos percentuais e horários, em ~/.claude-o-meter/usage.json. Janelas expiradas e capturas com mais de 900 segundos são invalidadas. Use --max-age para alterar a validade. A idade representa a captura da StatusLine, não necessariamente a resposta da API; a CLI pode repetir dados. Use uma conta por perfil Windows. A disponibilidade depende do plano e da versão do Claude Code. Nenhuma credencial é enviada ao ESP32.

## Testes

```powershell
python -m unittest discover -s tests -v
python monitor.py --once --demo
```

Testes locais de normalização e expiração; autenticação real e compilação/validação em hardware ainda pendentes.

## Licença

[MIT](LICENSE). Copyright (c) 2026 Bruno B. Vizzotto.
