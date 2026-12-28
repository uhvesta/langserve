package com.example.shop.v1;

import static io.grpc.MethodDescriptor.generateFullMethodName;

/**
 * <pre>
 * Sells things.
 * </pre>
 */
@javax.annotation.Generated(
    value = "by gRPC proto compiler (version 1.68.1)",
    comments = "Source: shop/v1/shop.proto")
@io.grpc.stub.annotations.GrpcGenerated
public final class ShopGrpc {

  private ShopGrpc() {}

  public static final java.lang.String SERVICE_NAME = "shop.v1.Shop";

  // Static method descriptors that strictly reflect the proto.
  private static volatile io.grpc.MethodDescriptor<com.example.shop.v1.GetOrderRequest,
      com.example.shop.v1.Order> getGetOrderMethod;

  @io.grpc.stub.annotations.RpcMethod(
      fullMethodName = SERVICE_NAME + '/' + "GetOrder",
      requestType = com.example.shop.v1.GetOrderRequest.class,
      responseType = com.example.shop.v1.Order.class,
      methodType = io.grpc.MethodDescriptor.MethodType.UNARY)
  public static io.grpc.MethodDescriptor<com.example.shop.v1.GetOrderRequest,
      com.example.shop.v1.Order> getGetOrderMethod() {
    io.grpc.MethodDescriptor<com.example.shop.v1.GetOrderRequest, com.example.shop.v1.Order> getGetOrderMethod;
    if ((getGetOrderMethod = ShopGrpc.getGetOrderMethod) == null) {
      synchronized (ShopGrpc.class) {
        if ((getGetOrderMethod = ShopGrpc.getGetOrderMethod) == null) {
          ShopGrpc.getGetOrderMethod = getGetOrderMethod =
              io.grpc.MethodDescriptor.<com.example.shop.v1.GetOrderRequest, com.example.shop.v1.Order>newBuilder()
              .setType(io.grpc.MethodDescriptor.MethodType.UNARY)
              .setFullMethodName(generateFullMethodName(SERVICE_NAME, "GetOrder"))
              .setSampledToLocalTracing(true)
              .setRequestMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  com.example.shop.v1.GetOrderRequest.getDefaultInstance()))
              .setResponseMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  com.example.shop.v1.Order.getDefaultInstance()))
              .setSchemaDescriptor(new ShopMethodDescriptorSupplier("GetOrder"))
              .build();
        }
      }
    }
    return getGetOrderMethod;
  }

  private static volatile io.grpc.MethodDescriptor<com.example.shop.v1.WatchRequest,
      com.example.shop.v1.Order> getWatchOrdersMethod;

  @io.grpc.stub.annotations.RpcMethod(
      fullMethodName = SERVICE_NAME + '/' + "WatchOrders",
      requestType = com.example.shop.v1.WatchRequest.class,
      responseType = com.example.shop.v1.Order.class,
      methodType = io.grpc.MethodDescriptor.MethodType.SERVER_STREAMING)
  public static io.grpc.MethodDescriptor<com.example.shop.v1.WatchRequest,
      com.example.shop.v1.Order> getWatchOrdersMethod() {
    io.grpc.MethodDescriptor<com.example.shop.v1.WatchRequest, com.example.shop.v1.Order> getWatchOrdersMethod;
    if ((getWatchOrdersMethod = ShopGrpc.getWatchOrdersMethod) == null) {
      synchronized (ShopGrpc.class) {
        if ((getWatchOrdersMethod = ShopGrpc.getWatchOrdersMethod) == null) {
          ShopGrpc.getWatchOrdersMethod = getWatchOrdersMethod =
              io.grpc.MethodDescriptor.<com.example.shop.v1.WatchRequest, com.example.shop.v1.Order>newBuilder()
              .setType(io.grpc.MethodDescriptor.MethodType.SERVER_STREAMING)
              .setFullMethodName(generateFullMethodName(SERVICE_NAME, "WatchOrders"))
              .setSampledToLocalTracing(true)
              .setRequestMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  com.example.shop.v1.WatchRequest.getDefaultInstance()))
              .setResponseMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  com.example.shop.v1.Order.getDefaultInstance()))
              .setSchemaDescriptor(new ShopMethodDescriptorSupplier("WatchOrders"))
              .build();
        }
      }
    }
    return getWatchOrdersMethod;
  }

  private static volatile io.grpc.MethodDescriptor<com.example.shop.v1.Order,
      com.example.shop.v1.Money> getUploadMethod;

  @io.grpc.stub.annotations.RpcMethod(
      fullMethodName = SERVICE_NAME + '/' + "Upload",
      requestType = com.example.shop.v1.Order.class,
      responseType = com.example.shop.v1.Money.class,
      methodType = io.grpc.MethodDescriptor.MethodType.CLIENT_STREAMING)
  public static io.grpc.MethodDescriptor<com.example.shop.v1.Order,
      com.example.shop.v1.Money> getUploadMethod() {
    io.grpc.MethodDescriptor<com.example.shop.v1.Order, com.example.shop.v1.Money> getUploadMethod;
    if ((getUploadMethod = ShopGrpc.getUploadMethod) == null) {
      synchronized (ShopGrpc.class) {
        if ((getUploadMethod = ShopGrpc.getUploadMethod) == null) {
          ShopGrpc.getUploadMethod = getUploadMethod =
              io.grpc.MethodDescriptor.<com.example.shop.v1.Order, com.example.shop.v1.Money>newBuilder()
              .setType(io.grpc.MethodDescriptor.MethodType.CLIENT_STREAMING)
              .setFullMethodName(generateFullMethodName(SERVICE_NAME, "Upload"))
              .setSampledToLocalTracing(true)
              .setRequestMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  com.example.shop.v1.Order.getDefaultInstance()))
              .setResponseMarshaller(io.grpc.protobuf.ProtoUtils.marshaller(
                  com.example.shop.v1.Money.getDefaultInstance()))
              .setSchemaDescriptor(new ShopMethodDescriptorSupplier("Upload"))
              .build();
        }
      }
    }
    return getUploadMethod;
  }

  /**
   * Creates a new async stub that supports all call types for the service
   */
  public static ShopStub newStub(io.grpc.Channel channel) {
    io.grpc.stub.AbstractStub.StubFactory<ShopStub> factory =
      new io.grpc.stub.AbstractStub.StubFactory<ShopStub>() {
        @java.lang.Override
        public ShopStub newStub(io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
          return new ShopStub(channel, callOptions);
        }
      };
    return ShopStub.newStub(factory, channel);
  }

  /**
   * Creates a new blocking-style stub that supports unary and streaming output calls on the service
   */
  public static ShopBlockingStub newBlockingStub(
      io.grpc.Channel channel) {
    io.grpc.stub.AbstractStub.StubFactory<ShopBlockingStub> factory =
      new io.grpc.stub.AbstractStub.StubFactory<ShopBlockingStub>() {
        @java.lang.Override
        public ShopBlockingStub newStub(io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
          return new ShopBlockingStub(channel, callOptions);
        }
      };
    return ShopBlockingStub.newStub(factory, channel);
  }

  /**
   * Creates a new ListenableFuture-style stub that supports unary calls on the service
   */
  public static ShopFutureStub newFutureStub(
      io.grpc.Channel channel) {
    io.grpc.stub.AbstractStub.StubFactory<ShopFutureStub> factory =
      new io.grpc.stub.AbstractStub.StubFactory<ShopFutureStub>() {
        @java.lang.Override
        public ShopFutureStub newStub(io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
          return new ShopFutureStub(channel, callOptions);
        }
      };
    return ShopFutureStub.newStub(factory, channel);
  }

  /**
   * <pre>
   * Sells things.
   * </pre>
   */
  public interface AsyncService {

    /**
     * <pre>
     * Gives one order.
     * </pre>
     */
    default void getOrder(com.example.shop.v1.GetOrderRequest request,
        io.grpc.stub.StreamObserver<com.example.shop.v1.Order> responseObserver) {
      io.grpc.stub.ServerCalls.asyncUnimplementedUnaryCall(getGetOrderMethod(), responseObserver);
    }

    /**
     */
    default void watchOrders(com.example.shop.v1.WatchRequest request,
        io.grpc.stub.StreamObserver<com.example.shop.v1.Order> responseObserver) {
      io.grpc.stub.ServerCalls.asyncUnimplementedUnaryCall(getWatchOrdersMethod(), responseObserver);
    }

    /**
     */
    default io.grpc.stub.StreamObserver<com.example.shop.v1.Order> upload(
        io.grpc.stub.StreamObserver<com.example.shop.v1.Money> responseObserver) {
      return io.grpc.stub.ServerCalls.asyncUnimplementedStreamingCall(getUploadMethod(), responseObserver);
    }
  }

  /**
   * Base class for the server implementation of the service Shop.
   * <pre>
   * Sells things.
   * </pre>
   */
  public static abstract class ShopImplBase
      implements io.grpc.BindableService, AsyncService {

    @java.lang.Override public final io.grpc.ServerServiceDefinition bindService() {
      return ShopGrpc.bindService(this);
    }
  }

  /**
   * A stub to allow clients to do asynchronous rpc calls to service Shop.
   * <pre>
   * Sells things.
   * </pre>
   */
  public static final class ShopStub
      extends io.grpc.stub.AbstractAsyncStub<ShopStub> {
    private ShopStub(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      super(channel, callOptions);
    }

    @java.lang.Override
    protected ShopStub build(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      return new ShopStub(channel, callOptions);
    }

    /**
     * <pre>
     * Gives one order.
     * </pre>
     */
    public void getOrder(com.example.shop.v1.GetOrderRequest request,
        io.grpc.stub.StreamObserver<com.example.shop.v1.Order> responseObserver) {
      io.grpc.stub.ClientCalls.asyncUnaryCall(
          getChannel().newCall(getGetOrderMethod(), getCallOptions()), request, responseObserver);
    }

    /**
     */
    public void watchOrders(com.example.shop.v1.WatchRequest request,
        io.grpc.stub.StreamObserver<com.example.shop.v1.Order> responseObserver) {
      io.grpc.stub.ClientCalls.asyncServerStreamingCall(
          getChannel().newCall(getWatchOrdersMethod(), getCallOptions()), request, responseObserver);
    }

    /**
     */
    public io.grpc.stub.StreamObserver<com.example.shop.v1.Order> upload(
        io.grpc.stub.StreamObserver<com.example.shop.v1.Money> responseObserver) {
      return io.grpc.stub.ClientCalls.asyncClientStreamingCall(
          getChannel().newCall(getUploadMethod(), getCallOptions()), responseObserver);
    }
  }

  /**
   * A stub to allow clients to do synchronous rpc calls to service Shop.
   * <pre>
   * Sells things.
   * </pre>
   */
  public static final class ShopBlockingStub
      extends io.grpc.stub.AbstractBlockingStub<ShopBlockingStub> {
    private ShopBlockingStub(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      super(channel, callOptions);
    }

    @java.lang.Override
    protected ShopBlockingStub build(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      return new ShopBlockingStub(channel, callOptions);
    }

    /**
     * <pre>
     * Gives one order.
     * </pre>
     */
    public com.example.shop.v1.Order getOrder(com.example.shop.v1.GetOrderRequest request) {
      return io.grpc.stub.ClientCalls.blockingUnaryCall(
          getChannel(), getGetOrderMethod(), getCallOptions(), request);
    }

    /**
     */
    public java.util.Iterator<com.example.shop.v1.Order> watchOrders(
        com.example.shop.v1.WatchRequest request) {
      return io.grpc.stub.ClientCalls.blockingServerStreamingCall(
          getChannel(), getWatchOrdersMethod(), getCallOptions(), request);
    }
  }

  /**
   * A stub to allow clients to do ListenableFuture-style rpc calls to service Shop.
   * <pre>
   * Sells things.
   * </pre>
   */
  public static final class ShopFutureStub
      extends io.grpc.stub.AbstractFutureStub<ShopFutureStub> {
    private ShopFutureStub(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      super(channel, callOptions);
    }

    @java.lang.Override
    protected ShopFutureStub build(
        io.grpc.Channel channel, io.grpc.CallOptions callOptions) {
      return new ShopFutureStub(channel, callOptions);
    }

    /**
     * <pre>
     * Gives one order.
     * </pre>
     */
    public com.google.common.util.concurrent.ListenableFuture<com.example.shop.v1.Order> getOrder(
        com.example.shop.v1.GetOrderRequest request) {
      return io.grpc.stub.ClientCalls.futureUnaryCall(
          getChannel().newCall(getGetOrderMethod(), getCallOptions()), request);
    }
  }

  private static final int METHODID_GET_ORDER = 0;
  private static final int METHODID_WATCH_ORDERS = 1;
  private static final int METHODID_UPLOAD = 2;

  private static final class MethodHandlers<Req, Resp> implements
      io.grpc.stub.ServerCalls.UnaryMethod<Req, Resp>,
      io.grpc.stub.ServerCalls.ServerStreamingMethod<Req, Resp>,
      io.grpc.stub.ServerCalls.ClientStreamingMethod<Req, Resp>,
      io.grpc.stub.ServerCalls.BidiStreamingMethod<Req, Resp> {
    private final AsyncService serviceImpl;
    private final int methodId;

    MethodHandlers(AsyncService serviceImpl, int methodId) {
      this.serviceImpl = serviceImpl;
      this.methodId = methodId;
    }

    @java.lang.Override
    @java.lang.SuppressWarnings("unchecked")
    public void invoke(Req request, io.grpc.stub.StreamObserver<Resp> responseObserver) {
      switch (methodId) {
        case METHODID_GET_ORDER:
          serviceImpl.getOrder((com.example.shop.v1.GetOrderRequest) request,
              (io.grpc.stub.StreamObserver<com.example.shop.v1.Order>) responseObserver);
          break;
        case METHODID_WATCH_ORDERS:
          serviceImpl.watchOrders((com.example.shop.v1.WatchRequest) request,
              (io.grpc.stub.StreamObserver<com.example.shop.v1.Order>) responseObserver);
          break;
        default:
          throw new AssertionError();
      }
    }

    @java.lang.Override
    @java.lang.SuppressWarnings("unchecked")
    public io.grpc.stub.StreamObserver<Req> invoke(
        io.grpc.stub.StreamObserver<Resp> responseObserver) {
      switch (methodId) {
        case METHODID_UPLOAD:
          return (io.grpc.stub.StreamObserver<Req>) serviceImpl.upload(
              (io.grpc.stub.StreamObserver<com.example.shop.v1.Money>) responseObserver);
        default:
          throw new AssertionError();
      }
    }
  }

  public static final io.grpc.ServerServiceDefinition bindService(AsyncService service) {
    return io.grpc.ServerServiceDefinition.builder(getServiceDescriptor())
        .addMethod(
          getGetOrderMethod(),
          io.grpc.stub.ServerCalls.asyncUnaryCall(
            new MethodHandlers<
              com.example.shop.v1.GetOrderRequest,
              com.example.shop.v1.Order>(
                service, METHODID_GET_ORDER)))
        .addMethod(
          getWatchOrdersMethod(),
          io.grpc.stub.ServerCalls.asyncServerStreamingCall(
            new MethodHandlers<
              com.example.shop.v1.WatchRequest,
              com.example.shop.v1.Order>(
                service, METHODID_WATCH_ORDERS)))
        .addMethod(
          getUploadMethod(),
          io.grpc.stub.ServerCalls.asyncClientStreamingCall(
            new MethodHandlers<
              com.example.shop.v1.Order,
              com.example.shop.v1.Money>(
                service, METHODID_UPLOAD)))
        .build();
  }

  private static abstract class ShopBaseDescriptorSupplier
      implements io.grpc.protobuf.ProtoFileDescriptorSupplier, io.grpc.protobuf.ProtoServiceDescriptorSupplier {
    ShopBaseDescriptorSupplier() {}

    @java.lang.Override
    public com.google.protobuf.Descriptors.FileDescriptor getFileDescriptor() {
      return com.example.shop.v1.ShopProto.getDescriptor();
    }

    @java.lang.Override
    public com.google.protobuf.Descriptors.ServiceDescriptor getServiceDescriptor() {
      return getFileDescriptor().findServiceByName("Shop");
    }
  }

  private static final class ShopFileDescriptorSupplier
      extends ShopBaseDescriptorSupplier {
    ShopFileDescriptorSupplier() {}
  }

  private static final class ShopMethodDescriptorSupplier
      extends ShopBaseDescriptorSupplier
      implements io.grpc.protobuf.ProtoMethodDescriptorSupplier {
    private final java.lang.String methodName;

    ShopMethodDescriptorSupplier(java.lang.String methodName) {
      this.methodName = methodName;
    }

    @java.lang.Override
    public com.google.protobuf.Descriptors.MethodDescriptor getMethodDescriptor() {
      return getServiceDescriptor().findMethodByName(methodName);
    }
  }

  private static volatile io.grpc.ServiceDescriptor serviceDescriptor;

  public static io.grpc.ServiceDescriptor getServiceDescriptor() {
    io.grpc.ServiceDescriptor result = serviceDescriptor;
    if (result == null) {
      synchronized (ShopGrpc.class) {
        result = serviceDescriptor;
        if (result == null) {
          serviceDescriptor = result = io.grpc.ServiceDescriptor.newBuilder(SERVICE_NAME)
              .setSchemaDescriptor(new ShopFileDescriptorSupplier())
              .addMethod(getGetOrderMethod())
              .addMethod(getWatchOrdersMethod())
              .addMethod(getUploadMethod())
              .build();
        }
      }
    }
    return result;
  }
}
