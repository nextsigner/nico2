import QtQuick
import QtQuick3D
import QtQuick3D.Particles3D

// Polvo que levantan los cascos de los caballos (partículas de Qt Quick 3D).
// Se carga con un Loader3D desde CarreraCaballos.qml: si esta versión de Runik no trae el módulo
// de partículas, no se carga y la carrera sigue igual, sin polvo.
Node {
    id: p
    property var carrera: null

    ParticleSystem3D {
        id: sistema
        SpriteParticle3D {
            id: polvo
            sprite: Texture { source: Qt.resolvedUrl("suelo/polvo.png") }
            maxAmount: 1800
            color: "#b89870"
            colorVariation: Qt.vector4d(0.06, 0.06, 0.06, 0.25)
            fadeInDuration: 120
            fadeOutDuration: 800
            billboard: true
        }
        Repeater3D {
            model: 5
            delegate: ParticleEmitter3D {
                required property int index
                readonly property real v: p.carrera ? p.carrera.vs[index] : 0
                particle: polvo
                // detrás de los cascos traseros
                position: p.carrera ? Qt.vector3d(p.carrera.carril(index), 2, p.carrera.zs[index] - 32) : Qt.vector3d(0, -100, 0)
                emitRate: Math.min(1, v / 143) * 70
                lifeSpan: 1000
                lifeSpanVariation: 350
                particleScale: 5
                particleScaleVariation: 2
                particleEndScale: 16
                particleEndScaleVariation: 4
                particleRotationVariation: Qt.vector3d(0, 0, 180)
                velocity: VectorDirection3D {
                    direction: Qt.vector3d(0, 16, -35)
                    directionVariation: Qt.vector3d(18, 10, 22)
                }
            }
        }
    }
}
