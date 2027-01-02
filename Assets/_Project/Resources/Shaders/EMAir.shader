// 전장의 공기. 바닥·길·장식 위, 캐릭터 아래에 한 장만 깐다.
// 나뭇가지 그림자, 잎 사이로 새는 빛, 흐르는 안개, 화면 가장자리의 깊이를 한 번에 그린다 (로비 그림의 안개 숲과 같은 빛).
Shader "ElementMage/Air"
{
    Properties
    {
        _MainTex ("R 그림자 G 안개 B 햇빛 A 결", 2D) = "black" {}
        _Shadow ("Shadow (sRGB, a = 세기)", Vector) = (0.5, 0.7, 0.65, 0.5)
        _Light ("Light (sRGB, a = 세기)", Vector) = (1, 1, 0.9, 0.5)
        _Fog ("Fog (sRGB, a = 세기)", Vector) = (0.9, 0.95, 0.9, 0.4)
        _Edge ("Edge (sRGB, a = 세기)", Vector) = (0.4, 0.6, 0.55, 0.5)
        _View ("카메라 중심 xy, 화면 반너비·반높이 zw", Vector) = (0, 0, 5.4, 9.6)
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Cull Off
        Lighting Off
        ZWrite Off
        ZTest Always
        Blend One OneMinusSrcAlpha

        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"

            struct Attributes { float4 positionOS : POSITION; };
            struct Varyings { float4 positionCS : SV_POSITION; float2 world : TEXCOORD0; };

            TEXTURE2D(_MainTex);
            SAMPLER(sampler_MainTex);
            CBUFFER_START(UnityPerMaterial)
                float4 _Shadow, _Light, _Fog, _Edge, _View;
            CBUFFER_END

            Varyings vert(Attributes v)
            {
                Varyings o;
                float3 w = TransformObjectToWorld(v.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(w);
                o.world = w.xy;
                return o;
            }

            // 앞 색 위에 새 색을 덮는다 (미리 곱한 알파)
            void Over(inout float4 acc, float3 color, float a)
            {
                a = saturate(a);
                acc = float4(acc.rgb * (1 - a) + color * a, acc.a * (1 - a) + a);
            }

            half4 frag(Varyings i) : SV_Target
            {
                float t = _Time.y;
                float4 near = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.world / 15.0 + float2(0.13, 0.31) + 0.0025 * sin(t * 0.55 + i.world.yx * 0.35));
                float fogA = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.world / float2(19.0, 12.0) + float2(t * 0.008, 0.1)).g;
                float fogB = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.world / float2(9.5, 7.0) + float2(0.7 - t * 0.013, 0.4)).g;

                float2 d = (i.world - _View.xy) / _View.zw;
                float edge = smoothstep(0.42, 1.25, length(d * float2(0.86, 0.96)));

                float4 acc = 0;
                Over(acc, _Shadow.rgb, near.r * _Shadow.a + (near.a - 0.5) * 0.05);
                Over(acc, _Light.rgb, near.b * _Light.a * (1 - 0.6 * edge));
                Over(acc, _Edge.rgb, edge * _Edge.a);
                Over(acc, _Fog.rgb, (fogA * 0.6 + fogB * 0.4) * _Fog.a * (0.7 + 0.5 * edge));

                float3 c = acc.rgb / max(acc.a, 0.0001);
            #ifndef UNITY_COLORSPACE_GAMMA
                c = SRGBToLinear(c);
            #endif
                return half4(c * acc.a, acc.a);
            }
            ENDHLSL
        }
    }
}
