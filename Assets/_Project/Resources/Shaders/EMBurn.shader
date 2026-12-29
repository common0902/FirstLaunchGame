// 상태이상(화상·젖음·씨앗)에 걸린 적 셰이더. 까만 몸은 그대로 두고 불은 머리에서, 물은 발치에서 물들어 온다. 하얀 눈은 물들지 않는다.
Shader "ElementMage/Burn"
{
    Properties
    {
        [PerRendererData] _MainTex ("Texture", 2D) = "white" {}
        _BurnColor ("Status Color (A = Strength)", Color) = (1, 0.45, 0.12, 0.8)
        _FromTop ("From Top (1) / From Bottom (0)", Float) = 1
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" "PreviewType" = "Plane" "CanUseSpriteAtlas" = "True" }
        Cull Off
        Lighting Off
        ZWrite Off
        ZTest Always
        Blend SrcAlpha OneMinusSrcAlpha

        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"

            struct Attributes { float4 positionOS : POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };
            struct Varyings { float4 positionCS : SV_POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };

            TEXTURE2D(_MainTex);
            SAMPLER(sampler_MainTex);
            CBUFFER_START(UnityPerMaterial)
                float4 _BurnColor;
                float _FromTop;
            CBUFFER_END

            Varyings vert(Attributes v)
            {
                Varyings o;
                o.positionCS = TransformObjectToHClip(v.positionOS.xyz);
                o.color = v.color * unity_SpriteColor;
                o.uv = v.uv;
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                half4 c = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv) * i.color;
                half3 src = c.rgb;
                half3 burn = _BurnColor.rgb;
                // 선형 색 공간에서 그대로 섞으면 탁한 분홍빛이 되므로 화면에 보이는 색 기준으로 계산한다
                #ifndef UNITY_COLORSPACE_GAMMA
                src = FastLinearToSRGB(src);
                burn = FastLinearToSRGB(burn);
                #endif
                half lum = dot(src, half3(0.299, 0.587, 0.114));
                // 적의 몸이 아주 어두우므로 어두운 곳에도 색이 드러나게 하고, 밝은 곳은 하얗게 빛나도록
                half3 ember = saturate(burn * (0.85 + 0.7 * lum) + saturate(lum - 0.6) * half3(0.3, 0.6, 0.5));
                // 몸은 그림의 아래 10%에서 위 85% 사이에 있다
                half up = saturate((i.uv.y - 0.12) / 0.62);
                half t = lerp(1.0 - up, up, _FromTop);
                half eye = smoothstep(0.62, 0.86, lum);
                half3 o = lerp(src, ember, _BurnColor.a * lerp(0.12, 1.0, t * t) * (1.0 - eye));
                #ifndef UNITY_COLORSPACE_GAMMA
                o = FastSRGBToLinear(o);
                #endif
                return half4(o, c.a);
            }
            ENDHLSL
        }
    }
}
