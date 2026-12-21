from registry import diagram, pick
from svg import Canvas, KINDS, LINE, MUTED, STROKES


@diagram('deploy-topology')
def deploy_topology(language):
    t = lambda english, vietnamese: pick(language, english, vietnamese)
    canvas = Canvas(920, 330, t('A server that takes desktop and browser clients',
                                'Một server nhận cả client desktop lẫn client trình duyệt'))
    green, blue, accent = STROKES['client'], STROKES['server'], STROKES['accent']

    canvas.box(30, 50, 210, 64, 'client', t('Desktop client', 'Client desktop'), ['UdpNetworkTransport'], mono_body=True)
    canvas.box(30, 196, 210, 64, 'client', t('Browser client', 'Client trình duyệt'),
               [t('page served over HTTPS', 'trang phục vụ qua HTTPS')])

    canvas.box(340, 196, 200, 64, 'accent', t('Reverse proxy', 'Reverse proxy'),
               [t('terminates TLS', 'kết thúc TLS')])
    canvas.rect(640, 30, 250, 250, *KINDS['server'][:2], radius=14)
    canvas.text(660, 56, t('Server host', 'Máy server'), 13, 700, color=KINDS['server'][2])
    canvas.box(660, 70, 210, 60, 'plain', t('UDP :7777', 'UDP :7777'), [t('entry 0, StartConnection port', 'entry 0, port của StartConnection')],
               title_mono=True)
    canvas.box(660, 196, 210, 60, 'plain', t('ws:// :8080/play', 'ws:// :8080/play'), [t('entry 1, Path /play', 'entry 1, Path /play')],
               title_mono=True)

    canvas.arrow([(240, 82), (660, 100)], green, start=True, label=t('UDP, open inbound 7777', 'UDP, mở inbound 7777'),
                 label_offset=(0, -8))
    canvas.arrow([(240, 228), (340, 228)], green, start=True, label='wss://', label_mono=True, label_offset=(0, -8))
    canvas.arrow([(540, 228), (660, 226)], accent, start=True, label='ws://', label_mono=True, label_offset=(0, -8))
    canvas.text(30, 300, t('Clients reach the server over IPv4 or IPv6. Allowed Origins on the server lists the origins that serve the page.',
                           'Client tới server qua IPv4 hoặc IPv6. Allowed Origins trên server liệt kê các origin phục vụ trang game.'), 12, color=MUTED)
    canvas.text(30, 318, t('Server and clients must be built from the same models, prefabs and scenes.',
                           'Server và client phải được build từ cùng model, prefab và scene.'), 12, color=MUTED)
    return canvas


@diagram('console-stack')
def console_stack(language):
    t = lambda english, vietnamese: pick(language, english, vietnamese)
    canvas = Canvas(920, 400, t('What a console server is made of', 'Server console gồm những gì'))
    rows = [
        ('code', t('Your server program', 'Chương trình server của bạn'), t('Main, ServerRunner, prefab registrations', 'Main, ServerRunner, đăng ký prefab'), 'MyGame/Server~/'),
        ('code', t('Shared game code', 'Code game dùng chung'), t('NetworkBehaviour classes that Unity compiles too', 'Class NetworkBehaviour mà Unity cũng biên dịch'), 'MyGame/Assets/'),
        ('host', t('Server API, console implementation', 'API server, bản console'), 'ServerRunner, NetworkManager, NetworkObject, NetworkBehaviour', 'com.fomoxa.networking/Standalone~/'),
        ('server', 'Core', 'Fomoxa.Networking', 'com.fomoxa.networking/Runtime/Core/'),
        ('neutral', t('Libraries', 'Thư viện'), 'Fomoxa.Net, Fomoxa.Attributes', 'com.fomoxa.networking/Runtime/Plugins/'),
    ]
    for index, (kind, title, body, where) in enumerate(rows):
        y = 30 + index * 66
        fill, stroke, ink = KINDS[kind]
        canvas.rect(30, y, 570, 50, fill, stroke, 10)
        canvas.text(50, y + 22, title, 13.5, 700, color=ink)
        canvas.text(50, y + 40, body, 12, 500, color=MUTED, mono=index > 1)
        canvas.text(620, y + 30, where, 12, 500, color=MUTED, mono=True)
        if index:
            canvas.arrow([(315, y - 16), (315, y)], LINE)
    canvas.text(30, 370, t('The Unity project stays the source of the models, the prefab ids and fingerprints, and the scene files.',
                           'Project Unity vẫn là nguồn của model, prefab id, fingerprint và scene file.'), 12, color=MUTED)
    canvas.text(30, 388, t('Fomoxa.Networking.Console.props builds the console implementation and Core into the assembly Fomoxa.Networking.',
                           'Fomoxa.Networking.Console.props dựng bản console và Core thành assembly Fomoxa.Networking.'), 12, color=MUTED)
    return canvas
