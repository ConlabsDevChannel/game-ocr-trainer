"""train.py의 작은 CNN을 OpenCV가 읽을 수 있는 ONNX 파일로 내보냅니다."""
import numpy as np
import onnx
from onnx.reference import ReferenceEvaluator
from onnx import helper, numpy_helper, TensorProto
from tensorflow import keras
import settings


def export():
    model_path = settings.latest_model()
    print("사용 모델", model_path.name)
    model = keras.models.load_model(model_path, compile=False)
    layers = model.layers
    expected = ["Rescaling", "Reshape", "Conv2D", "MaxPooling2D", "Conv2D",
                "MaxPooling2D", "Flatten", "Dense", "Dense"]
    if [type(layer).__name__ for layer in layers] != expected or settings.LABELS != "0123456789/":
        raise ValueError("모델 구조나 글자 순서가 바뀌었습니다. 변환 코드를 확인하세요.")

    nodes = []
    weights = []

    # Keras는 채널이 마지막, OpenCV는 채널이 두 번째입니다.
    # 입력값은 오버레이에서 먼저 255로 나눕니다.
    previous = "pixels"
    for i in (2, 4):
        layer = layers[i]
        kernel, bias = layer.get_weights()
        name = layer.name
        weights.append(numpy_helper.from_array(kernel.transpose(3, 2, 0, 1), name + "_w"))
        weights.append(numpy_helper.from_array(bias, name + "_b"))
        nodes.append(helper.make_node("Conv", [previous, name+"_w", name+"_b"], [name],
                                      kernel_shape=list(layer.kernel_size)))
        nodes.append(helper.make_node("Relu", [name], [name+"_relu"]))
        previous = name + "_pool"
        nodes.append(helper.make_node("MaxPool", [name+"_relu"], [previous],
                                      kernel_shape=[2, 2], strides=[2, 2]))

    # 한 줄로 펴기 전에 Keras의 채널 순서로 복원합니다.
    nodes.append(helper.make_node("Transpose", [previous], ["nhwc"], perm=[0, 2, 3, 1]))
    nodes.append(helper.make_node("Flatten", ["nhwc"], ["flat"]))
    previous = "flat"
    for i in (7, 8):
        kernel, bias = layers[i].get_weights()
        name = layers[i].name
        weights.append(numpy_helper.from_array(kernel.T, name+"_w"))
        weights.append(numpy_helper.from_array(bias, name+"_b"))
        nodes.append(helper.make_node("Gemm", [previous, name+"_w", name+"_b"], [name], transB=1))
        previous = name
        if i == 7:
            nodes.append(helper.make_node("Relu", [name], ["hidden"]))
            previous = "hidden"
    nodes.append(helper.make_node("Softmax", [previous], ["scores"], axis=1))

    inputs = helper.make_tensor_value_info("pixels", TensorProto.FLOAT, ["batch", 1, 28, 28])
    outputs = helper.make_tensor_value_info("scores", TensorProto.FLOAT, ["batch", 11])
    graph = helper.make_graph(nodes, "digits", [inputs], [outputs], weights)
    result = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 13)])
    onnx.checker.check_model(result)
    # 변환 방식과 모델 구조가 어긋나면 기존 파일을 덮어쓰지 않습니다.
    with np.load(settings.DATA) as data:
        if str(data["labels"]) != settings.LABELS:
            raise ValueError("데이터셋의 정답 순서를 확인하세요.")
        examples = data["x_valid"]
        examples = examples[np.linspace(0, len(examples) - 1, 22, dtype=int)]
    expected_scores = model(examples, training=False).numpy()
    pixels = examples[:, None, :, :].astype("float32") / 255
    actual_scores = ReferenceEvaluator(result).run(None, {"pixels": pixels})[0]
    np.testing.assert_allclose(actual_scores, expected_scores, atol=0.00001)

    folder = settings.HERE.parent / "game-ocr-overlay" / "backend" / "models"
    if not folder.parent.is_dir():
        folder = settings.HERE
    folder.mkdir(exist_ok=True)
    path = folder / "digits.onnx"
    temporary = path.with_suffix(".tmp")
    onnx.save(result, temporary)
    temporary.replace(path)
    print(path)


if __name__ == "__main__":
    export()
